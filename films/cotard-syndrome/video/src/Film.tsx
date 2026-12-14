import React from "react";
import { AbsoluteFill, Sequence, interpolate, useCurrentFrame } from "remotion";
import timeline from "./timeline.json";
import * as A from "./scenesA";
import * as B from "./scenesB";
import * as Cc from "./scenesC";
import { setTheme, C } from "./kit";

type Comp = React.FC<{ dur: number }>;
const Dep: Comp = (p) => <A.S15 {...p} word />;
const Fix: Comp = (p) => <Cc.S35 {...p} fix />;
const SCENES: Comp[] = [
  A.S00, A.S01, A.S02, A.S03, A.S04, A.S05, A.S06, A.S07, A.S08, A.S09,
  A.S10, A.S11, A.S12, A.S13, A.S14, A.S15, Dep,
  B.S17, B.S18, B.S19, B.S20, B.S21, B.S22, B.S23, B.S24, B.S25, B.S26, B.S27,
  B.S28, B.S29, B.S30, B.S31, B.S32, B.S33, B.S34,
  Cc.S35, Fix, Cc.S37, Cc.S38, Cc.S39, Cc.S40, Cc.S41, Cc.S42, Cc.S43, Cc.S44,
  Cc.S45, Cc.S46, Cc.S47, Cc.S48, Cc.S49,
];
export const END = 300;
const XF = 12;
const shots = timeline as { start: number; dur: number }[];
export const TOTAL = shots[shots.length - 1].start + shots[shots.length - 1].dur + END;

const FadeIn: React.FC<{ children: React.ReactNode; on: boolean }> = ({ children, on }) => {
  const f = useCurrentFrame();
  const o = on ? interpolate(f, [0, XF], [0, 1], { extrapolateRight: "clamp" }) : 1;
  return <AbsoluteFill style={{ opacity: o }}>{children}</AbsoluteFill>;
};

export const Film: React.FC<{ cyber?: boolean }> = ({ cyber = false }) => {
  setTheme(cyber);
  const all = [...shots.map((s, i) => ({ ...s, C: SCENES[i] })), { start: TOTAL - END, dur: END, C: Cc.SEnd as Comp }];
  return (
    <AbsoluteFill style={{ background: cyber ? "#05061A" : "#8C9BEA" }}>
      {all.map((s, i) => {
        const from = i === 0 ? 0 : s.start - XF;
        const d = s.dur + (i === 0 ? 0 : XF);
        return (
          <Sequence key={i} from={from} durationInFrames={d} premountFor={30}>
            <FadeIn on={i > 0}>
              <s.C dur={d} />
            </FadeIn>
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
