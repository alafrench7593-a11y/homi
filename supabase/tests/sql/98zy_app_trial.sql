-- =====================================================================
-- Essai HOMI de 72 h (20261217000100_app_trial.sql) : démarrage, idempotence, 72 h, expiration, ancien abonné,
-- second essai, écritures protégées pendant / après, my_access, crédits octroyés une fois, empreinte après suppression.
-- Comptes : Théa (essai), Tim (co-parent de Théa, sans abonnement), Bea (ancienne abonnée), Eva (abonnée),
--   Dora (essai puis suppression du compte), Dora bis (même adresse, nouveau compte).
-- =====================================================================
\set TA 'a7a70000-0000-4000-8000-000000000001'
\set TC 'a7a70000-0000-4000-8000-000000000002'
\set TB 'a7a70000-0000-4000-8000-000000000003'
\set TE 'a7a70000-0000-4000-8000-000000000004'
\set TD 'a7a70000-0000-4000-8000-000000000005'
\set TD2 'a7a70000-0000-4000-8000-000000000006'
\set TH 'a7a70000-0000-4000-8000-0000000000a1'

reset role; set request.jwt.claim.sub = '';
update public.premium_policy set strict = true;
insert into auth.users (id, email) values (:'TA', 'essai-thea@exemple.test'), (:'TC', 'essai-tim@exemple.test'),
  (:'TB', 'essai-bea@exemple.test'), (:'TE', 'essai-eva@exemple.test'), (:'TD', 'Essai.Dora@Exemple.test');
insert into public.households (id, name, created_by) values (:'TH', 'Foyer essai', :'TA');
insert into public.household_members (household_id, user_id, role) values (:'TH', :'TA', 'owner')
  on conflict (household_id, user_id) do update set role = 'owner';
insert into public.household_members (household_id, user_id, role) values (:'TH', :'TC', 'coparent') on conflict do nothing;
select tests.set_premium(:'TB', false); -- ancienne abonnée (ligne expirée)
select tests.set_premium(:'TE', true);  -- abonnée en cours

-- 1. Avant l'essai : aucun accès
set role authenticated; set request.jwt.claim.sub = :'TA';
select tests.ok(not (public.my_access() ->> 'premium')::boolean and (public.my_access() ->> 'trial_until') is null
  and not (public.my_access() ->> 'trial_used')::boolean and (public.my_access() ->> 'trial_started_at') is null,
  'essai : my_access avant l''essai (ni accès, ni essai)');
select tests.throws($$insert into public.mood_checkins (mood) values (4)$$, 'essai : écriture protégée refusée avant l''essai');

-- 2. Démarrage, 72 h, idempotence
create temp table at_r1 as select public.start_app_trial() as j;
select tests.ok((select j ->> 'status' from at_r1) = 'started', 'essai : démarrage');
select tests.ok((select (j ->> 'ends_at')::timestamptz - (j ->> 'started_at')::timestamptz from at_r1) = interval '72 hours',
  'essai : fin = début + 72 h');
select tests.ok((select abs(extract(epoch from (j ->> 'started_at')::timestamptz - now())) < 5 from at_r1), 'essai : horodatage du serveur');
create temp table at_r2 as select public.start_app_trial() as j;
select tests.ok((select j ->> 'status' from at_r2) = 'existing'
  and (select j ->> 'started_at' from at_r2) = (select j ->> 'started_at' from at_r1)
  and (select j ->> 'ends_at' from at_r2) = (select j ->> 'ends_at' from at_r1), 'essai : second appel idempotent (mêmes dates)');
select tests.ok(tests.count('select * from public.access_trials') = 1, 'essai : une seule ligne, visible par la personne');

-- 3. Pendant l'essai : accès complet
select tests.ok(public.has_premium(), 'essai : has_premium vrai pendant l''essai');
select tests.ok((public.my_access() ->> 'premium')::boolean
  and (public.my_access() ->> 'trial_until')::timestamptz = (select (j ->> 'ends_at')::timestamptz from at_r1)
  and (public.my_access() ->> 'trial_used')::boolean
  and (public.my_access() ->> 'trial_started_at')::timestamptz = (select (j ->> 'started_at')::timestamptz from at_r1)
  and (public.my_access() ->> 'tier') is null,
  'essai : my_access (trial_until = fin, trial_used, trial_started_at, pas de formule)');
insert into public.mood_checkins (mood) values (4);
select tests.ok((select count(*) from public.mood_checkins where user_id = :'TA') = 1, 'essai : écriture protégée acceptée pendant l''essai');
select tests.ok((public.credits_status() ->> 'monthly_remaining')::integer = 150, 'essai : 150 crédits Aura (grant.app_trial)');
select tests.ok(jsonb_path_exists(public.export_my_data(), '$.** ? (@.credits_granted == true)'), 'essai : présent dans l''export RGPD');
-- Aucune écriture directe
select tests.throws(format($$update public.access_trials set ends_at = now() + interval '30 days' where user_id = %L$$, :'TA'),
  'essai : prolongation directe refusée');
select tests.throws(format($$delete from public.access_trials where user_id = %L$$, :'TA'), 'essai : suppression directe refusée');
select tests.throws(format($$insert into public.access_trials (user_id, ends_at) values (%L, now() + interval '1 year')$$, :'TC'),
  'essai : insertion directe refusée');
select tests.throws($$select * from public.access_trial_fingerprints$$, 'essai : empreintes inaccessibles');
reset role;

select tests.ok((select count(*) from public.credit_ledger l join public.credit_accounts a on a.id = l.account_id
  where a.payer_id = :'TA' and l.kind = 'monthly_grant') = 1, 'essai : un seul octroi au grand livre');
select tests.ok((select credits_granted from public.access_trials where user_id = :'TA'), 'essai : octroi marqué');
select tests.ok((public.credits_reserve(:'TA', 'assistant_question', 'app-trial-test-0001') ->> 'ok')::boolean,
  'essai : crédits utilisables pendant l''essai');

-- 4. L'essai ne se propage pas au co-parent
set role authenticated; set request.jwt.claim.sub = :'TC';
select tests.ok(not public.has_premium(), 'essai : co-parent sans accès (essai non propagé)');
select tests.throws($$insert into public.mood_checkins (mood) values (4)$$, 'essai : co-parent : écriture protégée refusée');
select tests.ok(tests.count('select * from public.access_trials') = 0, 'essai : ligne d''essai d''autrui invisible');

-- 5. Ancienne abonnée : inéligible ; abonnée : premium
set role authenticated; set request.jwt.claim.sub = :'TB';
select tests.ok(public.start_app_trial() ->> 'status' = 'ineligible', 'essai : ancienne abonnée inéligible');
set role authenticated; set request.jwt.claim.sub = :'TE';
select tests.ok(public.start_app_trial() ->> 'status' = 'premium', 'essai : abonnée en cours → premium');
reset role;
select tests.ok((select count(*) from public.access_trials where user_id in (:'TB', :'TE')) = 0, 'essai : aucune ligne pour inéligible / premium');
set role anon; set request.jwt.claim.sub = '';
select tests.throws($$select public.start_app_trial()$$, 'essai : refusé sans connexion');
reset role;

-- 6. Expiration (on avance l'horloge de l'essai)
update public.access_trials set started_at = now() - interval '73 hours', ends_at = now() - interval '1 hour' where user_id = :'TA';
set role authenticated; set request.jwt.claim.sub = :'TA';
select tests.ok(not public.has_premium(), 'essai : has_premium faux après l''échéance');
select tests.ok(not (public.my_access() ->> 'premium')::boolean and (public.my_access() ->> 'trial_until') is null
  and (public.my_access() ->> 'trial_used')::boolean and (public.my_access() ->> 'trial_started_at') is not null,
  'essai : my_access après l''échéance (trial_until null, trial_used vrai)');
select tests.throws($$insert into public.mood_checkins (mood) values (5)$$, 'essai : écriture protégée refusée après l''échéance');
select tests.ok((select count(*) from public.mood_checkins where user_id = :'TA') = 1, 'essai : données de l''essai conservées');
select tests.ok(public.start_app_trial() ->> 'status' = 'ineligible', 'essai : deuxième essai refusé');
reset role;
select tests.ok((select ends_at < now() from public.access_trials where user_id = :'TA'), 'essai : jamais réinitialisé');
select tests.ok(public.credits_reserve(:'TA', 'assistant_question', 'app-trial-test-0002') ->> 'error' = 'premium_required',
  'essai : crédits inutilisables après l''échéance');
select tests.ok((select count(*) from public.credit_ledger l join public.credit_accounts a on a.id = l.account_id
  where a.payer_id = :'TA' and l.kind = 'monthly_grant') = 1, 'essai : toujours un seul octroi');

-- 7. Suppression du compte puis recréation avec la même adresse
set role authenticated; set request.jwt.claim.sub = :'TD';
select tests.ok(public.start_app_trial() ->> 'status' = 'started', 'essai : Dora démarre');
reset role; set request.jwt.claim.sub = '';
delete from auth.users where id = :'TD';
select tests.ok(not exists (select 1 from public.access_trials where user_id = :'TD'), 'essai : ligne supprimée avec le compte');
select tests.ok(exists (select 1 from public.access_trial_fingerprints where fingerprint = sha256(convert_to('essai.dora@exemple.test', 'UTF8'))),
  'essai : empreinte sha256 de l''adresse normalisée conservée');
select tests.ok((select count(*) from information_schema.columns where table_schema = 'public' and table_name = 'access_trial_fingerprints') = 1,
  'essai : empreinte sans autre donnée');
insert into auth.users (id, email) values (:'TD2', ' essai.dora@exemple.TEST');
set role authenticated; set request.jwt.claim.sub = :'TD2';
select tests.ok(public.start_app_trial() ->> 'status' = 'ineligible', 'essai : compte recréé avec la même adresse inéligible');
select tests.ok(not public.has_premium(), 'essai : compte recréé sans accès');
reset role; set request.jwt.claim.sub = '';

-- 8. Événements de mesure
insert into public.analytics_events (user_id, install_id, name, occurred_at)
  select :'TA', gen_random_uuid(), n, now()
  from unnest(array['onboarding_completed', 'trial_started', 'trial_day_1', 'trial_day_2', 'trial_expired',
                    'subscription_selected', 'purchase_completed', 'purchase_failed', 'purchase_restored',
                    'paywall_viewed', 'purchase_started']) n;
select tests.ok((select count(*) from public.analytics_events where user_id = :'TA') = 11, 'essai : nouveaux événements acceptés');
select tests.throws(format($$insert into public.analytics_events (user_id, install_id, name, occurred_at) values (%L, gen_random_uuid(), 'trial_hacked', now())$$, :'TA'),
  'essai : événement inconnu refusé');
delete from public.analytics_events where user_id = :'TA';

update public.premium_policy set strict = false;
