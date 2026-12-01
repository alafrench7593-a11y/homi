-- =====================================================================
-- Essai HOMI de 72 h sans carte (01/12/2026) — NON APPLIQUÉE en production : à déployer APRÈS
-- 20261203000100_paywall_analytics.sql, 20261204000100_paywall_designer_events.sql et
-- 20261205000100_paywall_refonte_events.sql, AVANT la diffusion de la version de l'application qui appelle
-- start_app_trial(). Voir docs/PAYWALL_ONBOARDING.md, section « Essai HOMI de 72 h ».
--
-- 1. access_trials : UNE ligne par compte (clé primaire user_id), écrite seulement par start_app_trial(), jamais
--    réinitialisée (réinstallation, reconnexion, autre appareil : même ligne). Lecture de sa propre ligne seulement.
-- 2. access_trial_fingerprints : empreinte NON réversible (sha256 de l'e-mail normalisé, rien d'autre) gardée après la
--    suppression du compte, pour refuser un second essai à un compte supprimé puis recréé avec la même adresse.
--    Aucune lecture ni écriture par un client.
-- 3. _app_trial_of(uid) : essai en cours (now() < ends_at). Intégré à _premium_of (donc has_premium, plan_limit,
--    _require_premium_write, outils payants…) pour la personne ELLE-MÊME seulement : les règles co-parent / Famille ne
--    regardent que les abonnements, l'essai d'un autre adulte ne se propage donc pas.
-- 4. _credit_payer_of : la personne en essai dépense sur son propre compte de crédits (dernier recours, après tout
--    abonnement) ; sans cela, les crédits de l'essai seraient inutilisables (credits_reserve → premium_required).
-- 5. my_access : trial_until (= ends_at pendant l'essai, sinon null), trial_used, trial_started_at ; « tier » ne
--    vient que d'un abonnement (null pendant un essai sans abonnement).
-- 6. start_app_trial() : idempotente, verrou par compte, crédits Aura 'grant.app_trial' (150 par défaut) une seule
--    fois via le grand livre existant (_credit_open_period, clé d'idempotence 'app_trial:<uid>').
-- 7. Export RGPD : rubrique « app_trial » (dates de l'essai, crédits octroyés).
-- 8. analytics_events : nouveaux noms d'événements (miroir de src/lib/analytics/events.ts : EVENT_NAMES).
-- Retour arrière : voir la fin du fichier.
-- =====================================================================

-- 1. Tables -------------------------------------------------------------------------------------
create table if not exists public.access_trials (
  user_id uuid primary key references auth.users(id) on delete cascade,
  started_at timestamptz not null default now(),
  ends_at timestamptz not null,
  credits_granted boolean not null default false,
  check (ends_at > started_at)
);
comment on table public.access_trials is
  'Essai HOMI de 72 h : une ligne par compte, écrite seulement par start_app_trial(), jamais réinitialisée.';
alter table public.access_trials enable row level security;
drop policy if exists access_trials_read_own on public.access_trials;
create policy access_trials_read_own on public.access_trials for select to authenticated using (user_id = auth.uid());
revoke all on public.access_trials from anon;
revoke insert, update, delete, truncate on public.access_trials from authenticated;
grant select on public.access_trials to authenticated;

create table if not exists public.access_trial_fingerprints (
  fingerprint bytea primary key check (octet_length(fingerprint) = 32)
);
comment on table public.access_trial_fingerprints is
  'sha256(lower(trim(e-mail))) des comptes ayant ouvert un essai HOMI. Aucune autre donnée ; conservé après suppression '
  'du compte pour refuser un second essai avec la même adresse. Aucun accès client.';
alter table public.access_trial_fingerprints enable row level security; -- aucune politique : invisible aux clients
revoke all on public.access_trial_fingerprints from anon, authenticated;

-- Empreinte de l'adresse : minuscules, espaces retirés ; null sans adresse
create or replace function public._app_trial_fingerprint(p_email text)
returns bytea language sql immutable set search_path = public as $$
  select case when nullif(lower(trim(p_email)), '') is null then null
              else sha256(convert_to(lower(trim(p_email)), 'UTF8')) end;
$$;

-- 2. Oracle interne ----------------------------------------------------------------------------
create or replace function public._app_trial_of(p_user uuid default auth.uid())
returns boolean language sql stable security definer set search_path = public as $$
  select p_user is not null and exists (select 1 from public.access_trials t where t.user_id = p_user and now() < t.ends_at);
$$;

-- _premium_of : dernière définition (20261126000100_credits_ia.sql § 1) à l'identique + essai de la personne elle-même
create or replace function public._premium_of(p_user uuid default auth.uid())
returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.subscriptions s
    where public._subscription_grants(s.status, s.expires_at, s.store, s.period_type)
      and (
        s.user_id = p_user
        -- Premium : UN seul autre adulte (règle de 20261105000100, inchangée)
        or (
          s.user_id in (
            select other.user_id from public.household_members me
            join public.household_members other on other.household_id = me.household_id and other.user_id <> me.user_id
            where me.user_id = p_user and me.role in ('owner','coparent') and other.role in ('owner','coparent')
          )
          and public._premium_partner_of(s.user_id) = p_user
        )
        -- Famille (26/11/2026) : tous les adultes (owner / coparent) d'un foyer de la personne abonnée
        or (
          s.tier = 'family'
          and s.user_id in (
            select other.user_id from public.household_members me
            join public.household_members other on other.household_id = me.household_id and other.user_id <> me.user_id
            where me.user_id = p_user and me.role in ('owner','coparent') and other.role in ('owner','coparent')
          )
        )
      )
  )
  -- Essai HOMI de 72 h (01/12/2026) : la personne elle-même seulement (jamais propagé aux autres adultes)
  or public._app_trial_of(p_user);
$$;
-- has_premium(p_user) = _asks_for_self(p_user) and _premium_of(p_user) (20261102000100, inchangée) : couvre l'essai.
-- _require_premium_write (20261113000100, inchangée) appelle _premium_of : écritures protégées ouvertes pendant l'essai.

-- 3. Payeur des crédits : dernière définition (20261126000100 § 6) + essai en dernier recours -----------------
create or replace function public._credit_payer_of(p_user uuid)
returns table (payer uuid, tier text) language sql stable security definer set search_path = public as $$
  select c.payer, c.tier from (
    select s.user_id as payer, s.tier, 1 as prio
    from public.subscriptions s
    where s.user_id = p_user and public._subscription_grants(s.status, s.expires_at, s.store, s.period_type)
    union all
    select s.user_id, s.tier, case when s.tier = 'family' then 2 else 3 end
    from public.subscriptions s
    where s.user_id <> p_user and public._subscription_grants(s.status, s.expires_at, s.store, s.period_type)
      and s.user_id in (
        select other.user_id from public.household_members me
        join public.household_members other on other.household_id = me.household_id and other.user_id <> me.user_id
        where me.user_id = p_user and me.role in ('owner','coparent') and other.role in ('owner','coparent'))
      and (s.tier = 'family' or public._premium_partner_of(s.user_id) = p_user)
    union all
    -- Essai HOMI (01/12/2026) : son propre compte, seulement si aucun abonnement ne paie pour la personne
    select p_user, 'premium', 4 where public._app_trial_of(p_user)
  ) c
  where p_user is not null
  order by c.prio, c.payer
  limit 1;
$$;

-- 4. my_access : dernière définition (20261126000100 § 10) + champs de l'essai ------------------------------
create or replace function public.my_access()
returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object(
    'premium', public._premium_of(auth.uid()),
    'ai', public._ai_plan_of(auth.uid()),
    -- Essai HOMI de 72 h : échéance pendant l'essai, sinon null
    'trial_until', (select t.ends_at from public.access_trials t where t.user_id = auth.uid() and now() < t.ends_at),
    'trial_used', exists (select 1 from public.access_trials t where t.user_id = auth.uid()),
    'trial_started_at', (select t.started_at from public.access_trials t where t.user_id = auth.uid()),
    'strict', public.premium_strict(),
    -- Nounou dans au moins un foyer : saisies de garde jamais bloquées par l'abonnement
    'caregiver', exists (select 1 from public.household_members m where m.user_id = auth.uid() and m.role = 'caregiver'),
    -- Formule qui ouvre Premium à la personne (26/11/2026) : premium | family | null — jamais déduite d'un essai seul
    'tier', (select p.tier from public._credit_payer_of(auth.uid()) p
             where exists (select 1 from public.subscriptions s where s.user_id = p.payer
                           and public._subscription_grants(s.status, s.expires_at, s.store, s.period_type))),
    'tools', coalesce((select jsonb_agg(jsonb_build_object('key', t.key, 'product_id', t.product_id,
        'owned', public._grant_active(auth.uid(), t.entitlement), 'allowed', public._has_tool_of(t.key, auth.uid())) order by t.position)
      from public.paid_tools t), '[]'::jsonb))
  where auth.uid() is not null;
$$;

-- 5. Crédits de l'essai -------------------------------------------------------------------------------
insert into public.credit_settings (key, value, description) values
  ('grant.app_trial', '150', 'Crédits Aura offerts une seule fois à l''ouverture de l''essai HOMI de 72 h (start_app_trial).')
on conflict (key) do nothing;

-- Octroi unique (idempotent : drapeau de la ligne + clé du grand livre 'app_trial:<uid>'). Ligne d'essai VERROUILLÉE
-- par l'appelant. Valables jusqu'à la fin de l'essai (période du compte = durée de l'essai).
create or replace function public._app_trial_grant_credits(p_user uuid)
returns void language plpgsql security definer set search_path = public as $$
declare t public.access_trials; v_acc uuid; v_key text := 'app_trial:' || p_user;
begin
  select * into t from public.access_trials where user_id = p_user;
  if t.user_id is null or t.credits_granted then return; end if;
  v_acc := public._credit_ensure_account(p_user, 'premium');
  perform 1 from public.credit_accounts where id = v_acc for update;
  if not exists (select 1 from public.credit_ledger where idempotency_key = v_key) then
    perform public._credit_open_period(v_acc, greatest(public._credit_int('grant.app_trial', 150), 0), t.started_at, t.ends_at,
      v_key, 'system', jsonb_build_object('tier', 'premium', 'trial', true, 'app_trial', true));
  end if;
  update public.access_trials set credits_granted = true where user_id = p_user;
end $$;

-- 6. RPC de l'application ------------------------------------------------------------------------------
-- Retour : { status: started | existing | ineligible | premium, started_at, ends_at } (horodatages du serveur).
create or replace function public.start_app_trial()
returns jsonb language plpgsql security definer set search_path = public, auth as $$
declare
  v_uid uuid := auth.uid();
  t public.access_trials;
  v_fp bytea;
begin
  if v_uid is null then
    raise exception 'Connexion requise' using errcode = '42501';
  end if;
  -- Appels simultanés (double tap, deux appareils) : traités l'un après l'autre
  perform pg_advisory_xact_lock(hashtextextended('app_trial:' || v_uid::text, 0));

  select * into t from public.access_trials where user_id = v_uid;
  if t.user_id is not null then
    if now() < t.ends_at then
      perform public._app_trial_grant_credits(v_uid); -- rattrapage, sans effet si déjà octroyés
      return jsonb_build_object('status', 'existing', 'started_at', t.started_at, 'ends_at', t.ends_at);
    end if;
    return jsonb_build_object('status', case when public._premium_of(v_uid) then 'premium' else 'ineligible' end,
      'started_at', t.started_at, 'ends_at', t.ends_at);
  end if;

  -- Accès déjà ouvert par un abonnement (le sien, celui du co-parent ou Famille)
  if public._premium_of(v_uid) then
    return jsonb_build_object('status', 'premium', 'started_at', null, 'ends_at', null);
  end if;
  -- A déjà eu un abonnement (quel que soit son statut) : pas d'essai
  if exists (select 1 from public.subscriptions s where s.user_id = v_uid) then
    return jsonb_build_object('status', 'ineligible', 'started_at', null, 'ends_at', null);
  end if;
  -- Compte supprimé puis recréé avec la même adresse : pas de second essai
  v_fp := public._app_trial_fingerprint((select u.email from auth.users u where u.id = v_uid));
  if v_fp is not null and exists (select 1 from public.access_trial_fingerprints f where f.fingerprint = v_fp) then
    return jsonb_build_object('status', 'ineligible', 'started_at', null, 'ends_at', null);
  end if;

  insert into public.access_trials (user_id, started_at, ends_at)
  values (v_uid, now(), now() + interval '72 hours')
  returning * into t;
  if v_fp is not null then
    insert into public.access_trial_fingerprints (fingerprint) values (v_fp) on conflict do nothing;
  end if;
  perform public._app_trial_grant_credits(v_uid);
  return jsonb_build_object('status', 'started', 'started_at', t.started_at, 'ends_at', t.ends_at);
end $$;

-- 7. Droits d'exécution ------------------------------------------------------------------------------
revoke execute on function public._app_trial_of(uuid), public._app_trial_fingerprint(text),
  public._app_trial_grant_credits(uuid), public._credit_payer_of(uuid) from public, anon, authenticated;
grant execute on function public._app_trial_of(uuid) to service_role;
revoke execute on function public.start_app_trial() from public, anon;
grant execute on function public.start_app_trial() to authenticated;
-- _premium_of et my_access : droits inchangés (create or replace les conserve)

-- 8. Export RGPD : rubrique « app_trial » (même chaînage que 20261209000100) ---------------------------------
-- L'empreinte n'est pas exportée : elle n'est rattachée à aucun compte (seulement le condensé de l'adresse).
do $$
begin
  if not exists (select 1 from pg_proc where proname = '_export_my_data_raw_app_trial' and pronamespace = 'public'::regnamespace) then
    alter function public._export_my_data_raw() rename to _export_my_data_raw_app_trial;
  end if;
end $$;
revoke execute on function public._export_my_data_raw_app_trial() from public, anon, authenticated;
create or replace function public._export_my_data_raw()
returns jsonb language plpgsql security definer set search_path = public as $$
declare v_uid uuid := auth.uid();
begin
  if coalesce(current_setting('homi.export_filter', true), '') <> 'on' then
    raise exception 'Export : utilisez export_my_data().' using errcode = '42501';
  end if;
  return public._export_my_data_raw_app_trial() || jsonb_build_object(
    'app_trial', (select jsonb_build_object('started_at', t.started_at, 'ends_at', t.ends_at, 'credits_granted', t.credits_granted)
                  from public.access_trials t where t.user_id = v_uid));
end $$;
revoke execute on function public._export_my_data_raw() from public, anon;
grant execute on function public._export_my_data_raw() to authenticated;

-- 9. Événements de mesure (consentement « mesure d'audience » et liste blanche des propriétés inchangés) ---------
-- Si les migrations analytics précédentes ne sont pas encore appliquées, la table n'existe pas : rien à faire ici,
-- et il faudra réappliquer ce bloc après elles (elles redéfinissent la contrainte sans ces noms).
do $$
begin
  if to_regclass('public.analytics_events') is not null then
    alter table public.analytics_events drop constraint if exists analytics_events_name_check;
    alter table public.analytics_events add constraint analytics_events_name_check check (name in (
      'onboarding_started', 'demo_completed', 'paywall_viewed', 'plan_selected', 'paywall_closed',
      'account_required', 'purchase_outcome', 'trial_confirmed', 'reminder_set',
      'onboarding_step_viewed', 'onboarding_answer', 'purchase_started',
      'demo_started', 'story_opened', 'aura_help_opened',
      -- Essai HOMI de 72 h et achat (01/12/2026)
      'onboarding_completed', 'trial_started', 'trial_day_1', 'trial_day_2', 'trial_expired',
      'subscription_selected', 'purchase_completed', 'purchase_failed', 'purchase_restored'));
  end if;
end $$;

-- =====================================================================
-- Retour arrière (à exécuter à la main si nécessaire) :
--   drop function if exists public.start_app_trial(), public._app_trial_grant_credits(uuid);
--   -- _premium_of, _credit_payer_of et my_access : réappliquer les définitions de 20261126000100_credits_ia.sql (§ 1, § 6, § 10)
--   drop function if exists public._app_trial_of(uuid), public._app_trial_fingerprint(text);
--   -- Export : drop function public._export_my_data_raw(); alter function public._export_my_data_raw_app_trial() rename to _export_my_data_raw;
--   --   grant execute on function public._export_my_data_raw() to authenticated;
--   drop table if exists public.access_trials, public.access_trial_fingerprints;
--   delete from public.credit_settings where key = 'grant.app_trial';
--   -- analytics_events : réappliquer la contrainte de 20261205000100_paywall_refonte_events.sql
--   --   (refusé tant que des lignes portent les nouveaux noms : les supprimer d'abord).
--   Les crédits déjà octroyés restent au grand livre (append-only).
-- =====================================================================
