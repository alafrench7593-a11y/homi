import React from 'react';
import { Composition, registerRoot } from 'remotion';
import data from './data.json';
import { Episode } from './Episode';
import { Launch } from './Launch';
import launch from './launch.json';
import { FPS } from './anim';

const Root: React.FC = () => (
  <>
    {Object.keys(data).map((ep) => (
      <Composition key={ep} id={ep} component={Episode as any} width={1080} height={1920} fps={FPS}
        durationInFrames={Math.ceil((data as any)[ep].duration * FPS)} defaultProps={{ ep, subtitles: true }} />
    ))}
    {Object.keys(launch).map((v) => (
      <Composition key={v} id={v} component={Launch as any} width={1080} height={1920} fps={FPS}
        durationInFrames={Math.ceil((launch as any)[v].duration * FPS)} defaultProps={{ vid: v }} />
    ))}
  </>
);
registerRoot(Root);
