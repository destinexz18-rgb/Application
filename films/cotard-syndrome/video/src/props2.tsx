import React from "react";
import { useCurrentFrame } from "remotion";
import { C, O, Txt, HeatWaves, SW } from "./kit";

export const useShot = (dur: number) => {
  const f = useCurrentFrame();
  return { f, at: (p: number) => Math.round(p * dur) };
};

export const Ground: React.FC<{ color?: string; y?: number }> = ({ color = C.sand, y = 860 }) => (
  <path d={`M0,${y} Q480,${y - 20} 960,${y} T1920,${y} L1920,1080 L0,1080 Z`} fill={color} {...O} />
);

export const Bench: React.FC<{ x: number; y: number; w?: number }> = ({ x, y, w = 360 }) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={-w / 2 + 20} y={-90} width={14} height={90} fill={C.brown} {...O} />
    <rect x={w / 2 - 34} y={-90} width={14} height={90} fill={C.brown} {...O} />
    <rect x={-w / 2} y={-110} width={w} height={26} rx={8} fill={C.orange} {...O} />
  </g>
);
export const BenchFront: React.FC<{ x: number; y: number; w?: number }> = ({ x, y, w = 360 }) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={-w / 2} y={-118} width={w} height={22} rx={8} fill={C.orange} {...O} />
  </g>
);

export const Palm: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => {
  const f = useCurrentFrame();
  const sw = Math.sin(f / 30) * 3;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path d="M-14,0 Q-24,-160 6,-320 L22,-318 Q0,-160 14,0 Z" fill={C.brown} {...O} />
      <g transform={`rotate(${sw} 14 -320)`}>
        {[-150, -110, -60, -20, 25].map((a, i) => (
          <path
            key={i}
            d="M14,-320 Q90,-370 170,-320 Q90,-340 14,-320 Z"
            fill={C.green}
            {...O}
            transform={`rotate(${a + 90} 14 -320)`}
          />
        ))}
      </g>
    </g>
  );
};

export const Building: React.FC<{ x: number; y: number; w: number; h: number; fill?: string; rows?: number; cols?: number; roof?: boolean }> = ({
  x,
  y,
  w,
  h,
  fill = C.cream,
  rows = 3,
  cols = 3,
  roof,
}) => (
  <g transform={`translate(${x} ${y})`}>
    {roof && <path d={`M-10,${-h} L${w * 0.12},${-h - 70} L${w * 0.88},${-h - 70} L${w + 10},${-h} Z`} fill={C.grayDark} {...O} />}
    <rect x={0} y={-h} width={w} height={h} fill={fill} {...O} />
    {Array.from({ length: rows }).map((_, r) =>
      Array.from({ length: cols }).map((__, c) => {
        const ww = (w - 40) / cols - 24;
        const hh = (h - 60) / rows - 34;
        return (
          <rect
            key={`${r}-${c}`}
            x={20 + 12 + c * ((w - 40) / cols)}
            y={-h + 30 + r * ((h - 60) / rows)}
            width={ww}
            height={hh}
            rx={ww / 2.5}
            fill={C.sky}
            {...O}
          />
        );
      }),
    )}
  </g>
);

export const Lamp: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={-8} y={-360} width={16} height={360} fill={C.ink} />
    <path d="M-34,-400 L34,-400 L22,-350 L-22,-350 Z" fill={C.yellow} {...O} />
    <path d="M-40,-400 L0,-430 L40,-400 Z" fill={C.ink} {...O} />
  </g>
);

export const Table: React.FC<{ x: number; y: number; w?: number; color?: string }> = ({ x, y, w = 500, color = C.orange }) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={-w / 2 + 30} y={-150} width={18} height={150} fill={C.brown} {...O} />
    <rect x={w / 2 - 48} y={-150} width={18} height={150} fill={C.brown} {...O} />
    <rect x={-w / 2} y={-170} width={w} height={28} rx={8} fill={color} {...O} />
  </g>
);

export const Kidney: React.FC<{ x: number; y: number; s?: number; face?: boolean; mood?: "smile" | "tired" }> = ({
  x,
  y,
  s = 1,
  face = true,
  mood = "smile",
}) => {
  const f = useCurrentFrame();
  const b = Math.sin(f / 15) * 4;
  return (
    <g transform={`translate(${x} ${y + b}) scale(${s})`}>
      <path
        d="M20,-150 Q140,-160 150,-30 Q160,110 30,140 Q-60,150 -40,60 Q-20,20 -50,-20 Q-90,-80 -40,-130 Q-10,-152 20,-150 Z"
        fill={C.red}
        {...O}
      />
      {face && (
        <g>
          <circle cx={30} cy={-20} r={7} fill={C.ink} />
          <circle cx={80} cy={-20} r={7} fill={C.ink} />
          <path d={mood === "smile" ? "M42,10 Q56,24 70,10" : "M42,16 L70,16"} fill="none" {...O} strokeWidth={4} />
          <ellipse cx={18} cy={4} rx={10} ry={6} fill={C.blush} />
          <ellipse cx={94} cy={4} rx={10} ry={6} fill={C.blush} />
        </g>
      )}
    </g>
  );
};

export const Book: React.FC<{ x: number; y: number; fill: string; title: string; w?: number; h?: number }> = ({
  x,
  y,
  fill,
  title,
  w = 300,
  h = 400,
}) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={14} y={14} width={w} height={h} rx={16} fill={C.white} {...O} />
    <rect width={w} height={h} rx={16} fill={fill} {...O} />
    <rect x={28} y={0} width={18} height={h} fill={C.ink} opacity={0.2} />
    <rect x={70} y={60} width={w - 110} height={80} rx={12} fill={C.white} {...O} />
    <Txt x={w / 2 + 18} y={101} size={40}>
      {title}
    </Txt>
  </g>
);

export const Monitor: React.FC<{ x: number; y: number }> = ({ x, y }) => {
  const f = useCurrentFrame();
  const off = (f * 4) % 200;
  return (
    <g transform={`translate(${x} ${y})`}>
      <rect x={90} y={0} width={20} height={300} fill={C.gray} {...O} />
      <rect x={0} y={-160} width={200} height={160} rx={16} fill={C.ink} {...O} />
      <clipPath id="mon">
        <rect x={14} y={-146} width={172} height={132} rx={8} />
      </clipPath>
      <g clipPath="url(#mon)">
        <path
          d={`M${-off},-80 ${Array.from({ length: 4 })
            .map((_, i) => `l40,0 l10,-30 l10,55 l10,-25 l30,0`)
            .join(" ")}`}
          fill="none"
          stroke={C.green}
          strokeWidth={5}
          strokeLinejoin="round"
          transform="translate(0 0)"
        />
      </g>
    </g>
  );
};

export const DialysisMachine: React.FC<{ x: number; y: number }> = ({ x, y }) => {
  const f = useCurrentFrame();
  return (
    <g transform={`translate(${x} ${y})`}>
      <rect x={0} y={-520} width={240} height={520} rx={24} fill={C.white} {...O} />
      <rect x={30} y={-490} width={180} height={110} rx={12} fill={C.sky} {...O} />
      <g transform={`translate(80 -290) rotate(${f * 3})`}>
        <circle r={44} fill={C.yellow} {...O} />
        <path d="M-30,0 L30,0 M0,-30 L0,30" {...O} />
      </g>
      <rect x={150} y={-330} width={56} height={90} rx={12} fill={C.mint} {...O} />
      <rect x={40} y={-190} width={160} height={30} rx={10} fill={C.lilac} {...O} />
      <circle cx={60} cy={-100} r={14} fill={C.green} {...O} />
      <circle cx={110} cy={-100} r={14} fill={C.orange} {...O} />
    </g>
  );
};

export const Arrow: React.FC<{ d: string; color?: string; p?: number }> = ({ d, color = C.ink, p = 1 }) => (
  <g opacity={p}>
    <path d={d} fill="none" stroke={color} strokeWidth={SW + 1} strokeLinecap="round" strokeDasharray="1 0" pathLength={1} strokeDashoffset={1 - p} />
  </g>
);

export const Cloud: React.FC<{ x: number; y: number; s?: number; rain?: boolean; fill?: string }> = ({ x, y, s = 1, rain, fill = C.gray }) => {
  const f = useCurrentFrame();
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {rain &&
        [-50, -10, 30, 70].map((dx, i) => {
          const dy = (f * 3 + i * 25) % 90;
          return <path key={i} d={`M${dx},${40 + dy} l-6,18`} stroke={C.sky} strokeWidth={6} strokeLinecap="round" opacity={1 - dy / 90} />;
        })}
      <path
        d="M-90,30 Q-120,30 -116,0 Q-112,-30 -80,-28 Q-76,-72 -30,-70 Q0,-100 40,-76 Q90,-90 100,-40 Q134,-34 126,0 Q120,30 90,30 Z"
        fill={fill}
        {...O}
      />
    </g>
  );
};

export const Bird: React.FC<{ x: number; y: number }> = ({ x, y }) => {
  const f = useCurrentFrame();
  const w = Math.sin(f / 4) * 10;
  return <path d={`M${x - 24},${y - w} Q${x - 10},${y - 10} ${x},${y} Q${x + 10},${y - 10} ${x + 24},${y - w}`} fill="none" {...O} strokeWidth={4} />;
};

export const Suitcase: React.FC<{ x: number; y: number; fill?: string }> = ({ x, y, fill = C.yellow }) => (
  <g transform={`translate(${x} ${y})`}>
    <path d="M-20,-110 L-20,-130 L20,-130 L20,-110" fill="none" {...O} />
    <rect x={-60} y={-110} width={120} height={100} rx={14} fill={fill} {...O} />
    <circle cx={-36} cy={-4} r={10} fill={C.ink} />
    <circle cx={36} cy={-4} r={10} fill={C.ink} />
  </g>
);

export { HeatWaves };
