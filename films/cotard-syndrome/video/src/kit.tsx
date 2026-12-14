import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { loadFont } from "@remotion/google-fonts/Nunito";
import { loadFont as loadUnbounded } from "@remotion/google-fonts/Unbounded";

export const { fontFamily: FONT } = loadFont("normal", {
  weights: ["600", "800"],
  subsets: ["cyrillic", "latin", "latin-ext"],
});

const { fontFamily: UNB } = loadUnbounded("normal", { weights: ["500", "700"], subsets: ["cyrillic", "latin"] });
export const T = { font: "", title: "" };

export const C = {
  ink: "#2B2D4A",
  dark: "#2B2D4A",
  blue: "#8C9BEA",
  blueDark: "#6F7CCF",
  night: "#5C62A8",
  peach: "#F7C59F",
  sand: "#F4D9A6",
  mint: "#B7E2CC",
  cream: "#FFF6E6",
  white: "#FFFFFF",
  skin: "#FAD2BC",
  blush: "#F59CA0",
  orange: "#F79A5B",
  pink: "#F6B4C6",
  yellow: "#F9D45C",
  green: "#93D3A2",
  lilac: "#C7B8F0",
  gray: "#C9CBDA",
  grayDark: "#9A9DB5",
  brown: "#8A5A44",
  red: "#F08A7E",
  sky: "#A9D4F5",
};

const FLAT = { ...C };
const CYBER: typeof C = {
  ink: "#BDF4FF",
  dark: "#0B0D26",
  blue: "#141A4A",
  blueDark: "#2A1E6E",
  night: "#0B0C2A",
  peach: "#3A0F4A",
  sand: "#4A1660",
  mint: "#0E3445",
  cream: "#121633",
  white: "#1A1F45",
  skin: "#D7A6C4",
  blush: "#FF4FA3",
  orange: "#FF4FA3",
  pink: "#C03FA8",
  yellow: "#9B2CD9",
  green: "#19D9A8",
  lilac: "#3B2577",
  gray: "#3A4072",
  grayDark: "#8E96D6",
  brown: "#4A3170",
  red: "#FF3D7F",
  sky: "#1E8FE0",
};
export const THEME = { cyber: false };
export const setTheme = (cyber: boolean) => {
  THEME.cyber = cyber;
  Object.assign(C, cyber ? CYBER : FLAT);
  T.font = FONT;
  T.title = cyber ? UNB : FONT;
};
T.font = FONT;
T.title = FONT;

// deterministic pseudo-random
const rnd = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
const TOWERS = Array.from({ length: 26 }).map((_, i) => {
  const w = 70 + rnd(i) * 120;
  const h = 260 + rnd(i + 50) * 520;
  const x = (i / 26) * 2000 - 40 + rnd(i + 9) * 30;
  const neon = rnd(i + 3) > 0.6 ? (rnd(i + 4) > 0.5 ? "#FF4FA3" : "#2BE0FF") : null;
  return { x, w, h, neon, far: i % 2 === 0 };
});
const RAIN = Array.from({ length: 110 }).map((_, i) => ({ x: rnd(i + 200) * 1960, sp: 28 + rnd(i + 300) * 22, len: 30 + rnd(i + 400) * 50, ph: rnd(i + 500) * 1080 }));

const CyberBackdrop: React.FC<{ tint: string }> = ({ tint }) => {
  const f = useCurrentFrame();
  return (
    <g>
      <defs>
        <linearGradient id="cybsky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#05061A" />
          <stop offset="0.6" stopColor="#1A0F3D" />
          <stop offset="1" stopColor="#3A1050" />
        </linearGradient>
      </defs>
      <rect width={1920} height={1080} fill="url(#cybsky)" />
      <rect width={1920} height={1080} fill={tint} opacity={0.35} />
      {TOWERS.map((t, i) => (
        <g key={i} opacity={t.far ? 0.3 : 0.45}>
          <rect x={t.x} y={1080 - t.h - (t.far ? 140 : 40)} width={t.w} height={t.h + 200} fill={t.far ? "#120E33" : "#0B0A24"} />
          {Array.from({ length: Math.floor(t.h / 34) }).map((__, r) =>
            [0, 1, 2].map((c) =>
              rnd(i * 97 + r * 7 + c) > 0.55 ? (
                <rect key={`${r}-${c}`} x={t.x + 10 + c * (t.w / 3.2)} y={1080 - t.h - (t.far ? 140 : 40) + 16 + r * 34} width={t.w / 5} height={8} fill={rnd(i + r + c * 3) > 0.7 ? "#FF4FA3" : "#2BE0FF"} opacity={0.35 + 0.35 * Math.abs(Math.sin((f + i * 13 + r * 5) / 40))} />
              ) : null,
            ),
          )}
          {t.neon && <rect x={t.x - 2} y={1080 - t.h - (t.far ? 140 : 40)} width={t.w + 4} height={4} fill={t.neon} />}
        </g>
      ))}
    </g>
  );
};
const RainFx: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <g stroke="#9FE8FF" strokeWidth={2} opacity={0.35} strokeLinecap="round">
      {RAIN.map((r, i) => {
        const y = ((r.ph + f * r.sp) % 1240) - 120;
        return <path key={i} d={`M${r.x},${y} l-6,${r.len}`} />;
      })}
    </g>
  );
};

export const SW = 5; // stroke width

// ---------- animation helpers ----------
export const useAppear = (delay = 0, damping = 18) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: f - delay, fps, config: { damping, mass: 0.8 } });
};
export const fade = (f: number, start: number, len = 15) =>
  interpolate(f, [start, start + len], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.ease),
  });
export const lerp = (f: number, a: number, b: number, from: number, to: number) =>
  interpolate(f, [a, b], [from, to], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.ease),
  });

// Pop-in group (scale+fade)
export const Pop: React.FC<{ delay?: number; x?: number; y?: number; children: React.ReactNode }> = ({
  delay = 0,
  x = 0,
  y = 0,
  children,
}) => {
  const s = useAppear(delay);
  return (
    <g transform={`translate(${x} ${y}) scale(${0.6 + 0.4 * s})`} opacity={s}>
      {children}
    </g>
  );
};

export const Rise: React.FC<{ delay?: number; children: React.ReactNode; dy?: number }> = ({
  delay = 0,
  children,
  dy = 40,
}) => {
  const s = useAppear(delay, 22);
  return (
    <g transform={`translate(0 ${(1 - s) * dy})`} opacity={s}>
      {children}
    </g>
  );
};

// ---------- canvas ----------
export const Stage: React.FC<{ bg: string; children: React.ReactNode }> = ({ bg, children }) =>
  THEME.cyber ? (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0, background: "#05061A" }}>
      <defs>
        <filter id="neon" filterUnits="userSpaceOnUse" x={-60} y={-60} width={2040} height={1200}>
          <feGaussianBlur in="SourceGraphic" stdDeviation="5" result="b" />
          <feColorMatrix in="b" type="matrix" values="1.3 0 0 0 0  0 1.3 0 0 0  0 0 1.6 0 0  0 0 0 0.9 0" result="bb" />
          <feMerge>
            <feMergeNode in="bb" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>
      <CyberBackdrop tint={bg} />
      <g filter="url(#neon)">{children}</g>
      <RainFx />
      <defs>
        <radialGradient id="vig" cx="50%" cy="50%" r="75%">
          <stop offset="0.55" stopColor="#000" stopOpacity={0} />
          <stop offset="1" stopColor="#000" stopOpacity={0.6} />
        </radialGradient>
      </defs>
      <rect width={1920} height={1080} fill="url(#vig)" />
    </svg>
  ) : (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0, background: bg }}>
      {children}
    </svg>
  );

// outlined tube (limbs)
export const Tube: React.FC<{ d: string; fill: string; w?: number }> = ({ d, fill, w = 28 }) => (
  <g fill="none" strokeLinecap="round" strokeLinejoin="round">
    <path d={d} stroke={C.ink} strokeWidth={w + SW * 2} />
    <path d={d} stroke={fill} strokeWidth={w} />
  </g>
);

export const O = { stroke: C.ink, strokeWidth: SW, strokeLinejoin: "round" as const, strokeLinecap: "round" as const };

// ---------- head ----------
export type Face = "neutral" | "sad" | "smile" | "sleep" | "blank" | "worried" | "open";
export type Hair = "short" | "bun" | "long" | "bald" | "beard" | "curly" | "bob";

export const Head: React.FC<{
  hair?: Hair;
  hairColor?: string;
  skin?: string;
  face?: Face;
  bandage?: boolean;
  blinkSeed?: number;
  sweat?: boolean;
  glasses?: boolean;
}> = ({ hair = "short", hairColor = C.dark, skin = C.skin, face = "neutral", bandage, blinkSeed = 0, sweat, glasses }) => {
  const f = useCurrentFrame();
  const t = (f + blinkSeed * 37) % 110;
  const blink = t < 5 && face !== "sleep" && face !== "blank";
  const eyesClosed = face === "sleep" || blink;
  return (
    <g>
      {hair === "long" && (
        <path d="M-66,-470 Q-80,-380 -60,-372 L60,-372 Q80,-380 66,-470 Z" fill={hairColor} {...O} />
      )}
      {hair === "bob" && (
        <path d="M-70,-480 Q-78,-410 -62,-405 L62,-405 Q78,-410 70,-480 Z" fill={hairColor} {...O} />
      )}
      <circle cx={-60} cy={-462} r={13} fill={skin} {...O} />
      <circle cx={60} cy={-462} r={13} fill={skin} {...O} />
      <ellipse cx={0} cy={-468} rx={60} ry={64} fill={skin} {...O} />
      {/* hair */}
      {(hair === "short" || hair === "bun" || hair === "long" || hair === "beard" || hair === "bob") && (
        <path
          d="M-61,-478 Q-66,-548 0,-544 Q66,-548 61,-478 Q44,-506 14,-503 Q-14,-512 -40,-500 Q-54,-494 -61,-478 Z"
          fill={hairColor}
          {...O}
        />
      )}
      {hair === "curly" && (
        <g fill={hairColor} {...O}>
          {[-48, -24, 0, 24, 48].map((x, i) => (
            <circle key={i} cx={x} cy={-522 + Math.abs(x) * 0.35} r={24} />
          ))}
        </g>
      )}
      {hair === "bun" && <circle cx={4} cy={-552} r={24} fill={hairColor} {...O} />}
      {hair === "beard" && (
        <path d="M-52,-450 Q-50,-392 0,-388 Q50,-392 52,-450 Q30,-420 0,-424 Q-30,-420 -52,-450 Z" fill={hairColor} {...O} />
      )}
      {/* blush */}
      {face !== "blank" && (
        <g fill={C.blush} opacity={0.55}>
          <ellipse cx={-34} cy={-444} rx={11} ry={7} />
          <ellipse cx={34} cy={-444} rx={11} ry={7} />
        </g>
      )}
      {/* eyes */}
      {face === "blank" ? (
        <g {...O} fill="none" opacity={0.6}>
          <circle cx={-21} cy={-466} r={6} />
          <circle cx={21} cy={-466} r={6} />
        </g>
      ) : eyesClosed ? (
        <g {...O} fill="none">
          <path d={face === "sleep" ? "M-30,-466 Q-21,-458 -12,-466" : "M-29,-466 L-13,-466"} />
          <path d={face === "sleep" ? "M12,-466 Q21,-458 30,-466" : "M13,-466 L29,-466"} />
        </g>
      ) : (
        <g fill={C.ink}>
          <circle cx={-21} cy={-466} r={6} />
          <circle cx={21} cy={-466} r={6} />
        </g>
      )}
      {(face === "worried" || face === "sad") && (
        <g {...O} fill="none" strokeWidth={4}>
          <path d="M-32,-487 L-13,-492" />
          <path d="M32,-487 L13,-492" />
        </g>
      )}
      {glasses && (
        <g {...O} fill="none" strokeWidth={4}>
          <circle cx={-21} cy={-466} r={16} />
          <circle cx={21} cy={-466} r={16} />
          <path d="M-5,-466 L5,-466" />
        </g>
      )}
      {/* nose */}
      {hair !== "beard" || true ? <path d="M2,-458 Q-7,-444 5,-441" fill="none" {...O} strokeWidth={4} /> : null}
      {/* mouth */}
      {hair !== "beard" && (
        <g fill="none" {...O} strokeWidth={4}>
          {face === "smile" && <path d="M-13,-428 Q0,-416 13,-428" />}
          {(face === "neutral" || face === "blank" || face === "sleep") && <path d="M-9,-426 L9,-426" />}
          {(face === "sad" || face === "worried") && <path d="M-11,-422 Q0,-431 11,-422" />}
          {face === "open" && <ellipse cx={0} cy={-425} rx={7} ry={6} fill={C.ink} />}
        </g>
      )}
      {bandage && (
        <g>
          <path d="M-62,-505 Q0,-528 62,-505 L60,-486 Q0,-508 -60,-486 Z" fill={C.white} {...O} />
          <path d="M28,-512 l14,-6 M33,-504 l4,-16" {...O} strokeWidth={3} />
        </g>
      )}
      {sweat && (
        <g>
          <path d="M70,-500 q8,14 0,20 q-8,-6 0,-20 Z" fill={C.sky} {...O} strokeWidth={3} />
          <path d="M-74,-486 q7,12 0,17 q-7,-5 0,-17 Z" fill={C.sky} {...O} strokeWidth={3} />
        </g>
      )}
    </g>
  );
};

// ---------- person ----------
export type Arm = "down" | "wave" | "hold" | "point" | "hip" | "up" | "phone" | "chest";
export type PersonProps = {
  x: number;
  y: number;
  s?: number;
  pose?: "stand" | "sit";
  top?: string;
  bottom?: string;
  shorts?: boolean;
  dress?: boolean;
  coat?: string;
  hair?: Hair;
  hairColor?: string;
  face?: Face;
  skin?: string;
  left?: Arm;
  right?: Arm;
  bandage?: boolean;
  seed?: number;
  flip?: boolean;
  dashed?: boolean;
  sweat?: boolean;
  glasses?: boolean;
  walk?: boolean;
  opacity?: number;
};

const armPath = (a: Arm, side: -1 | 1, f: number) => {
  const sx = 58 * side;
  const sy = -368;
  switch (a) {
    case "wave": {
      const sw = Math.sin(f / 6) * 14;
      return `M${sx},${sy} Q${sx + 50 * side},${sy - 40} ${sx + (40 + sw) * side},${sy - 120}`;
    }
    case "up":
      return `M${sx},${sy} Q${sx + 40 * side},${sy - 60} ${sx + 30 * side},${sy - 130}`;
    case "hold":
      return `M${sx},${sy} Q${sx + 14 * side},${sy + 70} ${sx - 30 * side},${sy + 90}`;
    case "point":
      return `M${sx},${sy} Q${sx + 60 * side},${sy + 10} ${sx + 120 * side},${sy - 10}`;
    case "hip":
      return `M${sx},${sy} Q${sx + 45 * side},${sy + 50} ${sx + 8 * side},${sy + 105}`;
    case "phone":
      return `M${sx},${sy} Q${sx + 30 * side},${sy + 60} ${sx - 10 * side},${sy - 50}`;
    case "chest":
      return `M${sx},${sy} Q${sx + 20 * side},${sy + 80} ${sx - 50 * side},${sy + 40}`;
    default:
      return `M${sx},${sy} Q${sx + 18 * side},${sy + 70} ${sx + 14 * side},${sy + 138}`;
  }
};
const handPos = (d: string) => {
  const m = d.trim().split(" ");
  const last = m[m.length - 1].split(",").map(Number);
  return last;
};

export const Person: React.FC<PersonProps> = (p) => {
  const f = useCurrentFrame();
  const {
    x,
    y,
    s = 1,
    pose = "stand",
    top = C.white,
    bottom = C.orange,
    shorts = false,
    dress = false,
    coat,
    hair = "short",
    hairColor = C.dark,
    face = "neutral",
    skin = C.skin,
    left = "down",
    right = "down",
    bandage,
    seed = 0,
    flip,
    dashed,
    sweat,
    glasses,
    walk,
    opacity = 1,
  } = p;
  const breathe = 1 + Math.sin((f + seed * 20) / 22) * 0.008;
  const sit = pose === "sit";
  const up = sit ? 105 : 0;
  const step = walk ? Math.sin(f / 5) * 14 : 0;
  const la = armPath(left, -1, f + seed * 7);
  const ra = armPath(right, 1, f + seed * 7);
  const [lhx, lhy] = handPos(la);
  const [rhx, rhy] = handPos(ra);
  const legL = sit ? "M-24,-110 L-30,-75 L-32,-18" : `M-24,-215 L${-28 + step},-18`;
  const legR = sit ? "M24,-110 L30,-75 L32,-18" : `M24,-215 L${28 - step},-18`;
  return (
    <g
      transform={`translate(${x} ${y + (walk ? Math.abs(Math.sin(f / 5)) * -6 : 0)}) scale(${(flip ? -1 : 1) * s} ${s})`}
      opacity={opacity}
      strokeDasharray={dashed ? "14 12" : undefined}
    >
      {/* legs */}
      <Tube d={legL} fill={skin} w={28} />
      <Tube d={legR} fill={skin} w={28} />
      <ellipse cx={sit ? -36 : -34 + step} cy={-10} rx={26} ry={13} fill={skin} {...O} />
      <ellipse cx={sit ? 36 : 34 - step} cy={-10} rx={26} ry={13} fill={skin} {...O} />
      <g transform={`translate(0 ${up}) scale(1 ${breathe})`} style={{ transformOrigin: "0px -200px" }}>
        {/* bottom */}
        {!dress && !sit && (
          <path
            d={
              shorts
                ? "M-54,-262 L54,-262 L60,-165 L8,-165 L0,-205 L-8,-165 L-60,-165 Z"
                : "M-54,-262 L54,-262 L52,-30 L8,-30 L0,-200 L-8,-30 L-52,-30 Z"
            }
            fill={bottom}
            {...O}
          />
        )}
        {!dress && sit && (
          <path d="M-56,-262 L56,-262 L62,-205 L60,-150 L-60,-150 L-62,-205 Z" fill={bottom} {...O} />
        )}
        {dress && (
          <path
            d={sit ? "M-56,-270 L56,-270 L78,-140 L-78,-140 Z" : "M-56,-270 L56,-270 L84,-130 L-84,-130 Z"}
            fill={top}
            {...O}
          />
        )}
        {/* neck */}
        <rect x={-13} y={-410} width={26} height={32} fill={skin} {...O} />
        {/* torso */}
        <path
          d="M-48,-388 Q-64,-388 -64,-360 L-56,-252 L56,-252 L64,-360 Q64,-388 48,-388 Q24,-370 0,-370 Q-24,-370 -48,-388 Z"
          fill={top}
          {...O}
        />
        {coat && (
          <g>
            <path d="M-66,-384 L-68,-150 L-8,-150 L-14,-372 Z" fill={coat} {...O} />
            <path d="M66,-384 L68,-150 L8,-150 L14,-372 Z" fill={coat} {...O} />
          </g>
        )}
        {/* arms */}
        <Tube d={la} fill={coat ?? skin} w={24} />
        <Tube d={ra} fill={coat ?? skin} w={24} />
        <circle cx={lhx} cy={lhy} r={14} fill={skin} {...O} />
        <circle cx={rhx} cy={rhy} r={14} fill={skin} {...O} />
        {right === "phone" && (
          <rect x={rhx - 12} y={rhy - 44} width={24} height={40} rx={5} fill={C.orange} {...O} />
        )}
        <g transform={`rotate(${Math.sin((f + seed * 30) / 40) * 2} 0 -410)`}>
          <Head
            hair={hair}
            hairColor={hairColor}
            skin={skin}
            face={face}
            bandage={bandage}
            blinkSeed={seed}
            sweat={sweat}
            glasses={glasses}
          />
        </g>
      </g>
    </g>
  );
};

// ---------- props ----------
export const Bubble: React.FC<{
  x: number;
  y: number;
  w: number;
  h: number;
  tail?: "left" | "right" | "none";
  think?: boolean;
  fill?: string;
  children?: React.ReactNode;
}> = ({ x, y, w, h, tail = "left", think, fill = C.white, children }) => (
  <g transform={`translate(${x} ${y})`}>
    {think ? (
      <g fill={fill} {...O}>
        <circle cx={tail === "left" ? 20 : w - 20} cy={h + 34} r={10} />
        <circle cx={tail === "left" ? 44 : w - 44} cy={h + 12} r={16} />
      </g>
    ) : tail !== "none" ? (
      <path
        d={tail === "left" ? `M40,${h - 4} L20,${h + 40} L90,${h - 4}` : `M${w - 40},${h - 4} L${w - 20},${h + 40} L${w - 90},${h - 4}`}
        fill={fill}
        {...O}
      />
    ) : null}
    <rect width={w} height={h} rx={think ? h / 2.2 : 34} fill={fill} {...O} />
    {tail !== "none" && !think && (
      <path
        d={tail === "left" ? `M42,${h - 4} L88,${h - 4}` : `M${w - 42},${h - 4} L${w - 88},${h - 4}`}
        stroke={fill}
        strokeWidth={SW + 2}
      />
    )}
    {children}
  </g>
);

export const Txt: React.FC<{
  x: number;
  y: number;
  size?: number;
  color?: string;
  weight?: number;
  anchor?: "start" | "middle" | "end";
  children: React.ReactNode;
  opacity?: number;
}> = ({ x, y, size = 48, color = C.ink, weight = 800, anchor = "middle", children, opacity = 1 }) => (
  <text
    x={x}
    y={y}
    fontFamily={T.font}
    fontSize={size}
    fontWeight={weight}
    fill={color}
    textAnchor={anchor}
    dominantBaseline="middle"
    opacity={opacity}
  >
    {children}
  </text>
);

export const Card: React.FC<{ x: number; y: number; w: number; h: number; fill?: string; r?: number; children?: React.ReactNode }> = ({
  x,
  y,
  w,
  h,
  fill = C.white,
  r = 28,
  children,
}) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={10} y={12} width={w} height={h} rx={r} fill={C.ink} opacity={0.18} />
    <rect width={w} height={h} rx={r} fill={fill} {...O} />
    {children}
  </g>
);

// motion lines (like the "zz" stress marks)
export const Zig: React.FC<{ x: number; y: number; rot?: number; color?: string }> = ({ x, y, rot = 0, color = C.ink }) => {
  const f = useCurrentFrame();
  const o = 0.5 + 0.5 * Math.sin(f / 5);
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot})`} opacity={o} fill="none" stroke={color} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round">
      <path d="M0,0 l8,-14 l6,10 l8,-16" />
      <path d="M-30,10 l6,-12 l6,8 l6,-14" />
    </g>
  );
};

export const Sun: React.FC<{ x: number; y: number; r?: number }> = ({ x, y, r = 80 }) => {
  const f = useCurrentFrame();
  return (
    <g transform={`translate(${x} ${y}) rotate(${f / 6})`}>
      {Array.from({ length: 10 }).map((_, i) => (
        <path
          key={i}
          d={`M0,${-r - 18} L0,${-r - 48}`}
          stroke={C.ink}
          strokeWidth={SW}
          strokeLinecap="round"
          transform={`rotate(${i * 36})`}
        />
      ))}
      <circle r={r} fill={C.yellow} {...O} />
    </g>
  );
};

export const HeatWaves: React.FC<{ x: number; y: number; n?: number; color?: string }> = ({ x, y, n = 3, color = C.ink }) => {
  const f = useCurrentFrame();
  return (
    <g transform={`translate(${x} ${y})`} fill="none" stroke={color} strokeWidth={4} strokeLinecap="round" opacity={0.55}>
      {Array.from({ length: n }).map((_, i) => {
        const ph = (f / 8 + i) % (Math.PI * 2);
        const dy = -((f * 0.8 + i * 30) % 90);
        return (
          <path
            key={i}
            d={`M${i * 60},${dy} q10,-15 0,-30 q-10,-15 0,-30`}
            opacity={1 - Math.abs(dy) / 90}
            transform={`translate(${Math.sin(ph) * 3} 0)`}
          />
        );
      })}
    </g>
  );
};

export const Plant: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M0,-60 Q-40,-120 -10,-170 Q10,-120 0,-60" fill={C.green} {...O} />
    <path d="M0,-60 Q40,-110 30,-150 Q0,-110 0,-60" fill={C.green} {...O} />
    <path d="M-34,-62 L34,-62 L26,0 L-26,0 Z" fill={C.orange} {...O} />
  </g>
);

export const Window: React.FC<{ x: number; y: number; w?: number; h?: number; sky?: string; children?: React.ReactNode }> = ({
  x,
  y,
  w = 300,
  h = 360,
  sky = C.sky,
  children,
}) => (
  <g transform={`translate(${x} ${y})`}>
    <rect width={w} height={h} rx={10} fill={sky} {...O} />
    {children}
    <path d={`M${w / 2},0 L${w / 2},${h} M0,${h / 2} L${w},${h / 2}`} {...O} />
    <rect width={w} height={h} rx={10} fill="none" {...O} strokeWidth={SW + 3} />
  </g>
);

export const Bed: React.FC<{ x: number; y: number; blanket?: string; children?: React.ReactNode }> = ({
  x,
  y,
  blanket = C.lilac,
  children,
}) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={-20} y={-230} width={30} height={260} rx={8} fill={C.gray} {...O} />
    <rect x={590} y={-140} width={30} height={170} rx={8} fill={C.gray} {...O} />
    <rect x={0} y={-90} width={600} height={60} rx={12} fill={C.white} {...O} />
    <ellipse cx={90} cy={-110} rx={80} ry={34} fill={C.white} {...O} />
    {children}
    <path d="M150,-92 Q160,-170 300,-168 Q470,-170 590,-110 L590,-80 L150,-80 Z" fill={blanket} {...O} />
  </g>
);

// head lying on a pillow
export const LyingHead: React.FC<{ x: number; y: number; face?: Face; hair?: Hair; hairColor?: string; s?: number }> = ({
  x,
  y,
  face = "neutral",
  hair = "bob",
  hairColor = C.brown,
  s = 0.8,
}) => (
  <g transform={`translate(${x} ${y}) rotate(-78) scale(${s}) translate(0 470)`}>
    <Head face={face} hair={hair} hairColor={hairColor} />
  </g>
);

export const Door: React.FC<{ x: number; y: number; open?: number; fill?: string; label?: string; light?: string }> = ({
  x,
  y,
  open = 0,
  fill = C.lilac,
  label,
  light = C.cream,
}) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={-6} y={-526} width={272} height={532} fill={light} {...O} />
    <g transform={`translate(0 0) scale(${1 - open * 0.75} 1)`}>
      <rect x={0} y={-520} width={260} height={520} rx={6} fill={fill} {...O} />
      <rect x={30} y={-480} width={200} height={200} rx={6} fill="none" {...O} />
      <rect x={30} y={-250} width={200} height={210} rx={6} fill="none" {...O} />
      <circle cx={225} cy={-270} r={16} fill={C.yellow} {...O} />
    </g>
    {label && (
      <g>
        <rect x={20} y={-600} width={220} height={56} rx={12} fill={C.white} {...O} />
        <Txt x={130} y={-571} size={30}>
          {label}
        </Txt>
      </g>
    )}
  </g>
);

export const Floor: React.FC<{ y?: number; color?: string }> = ({ y = 900, color = C.blueDark }) => (
  <rect x={0} y={y} width={1920} height={1080 - y} fill={color} opacity={0.35} />
);

export const Cup: React.FC<{ x: number; y: number; steam?: boolean }> = ({ x, y, steam }) => (
  <g transform={`translate(${x} ${y})`}>
    {steam && <HeatWaves x={-8} y={-50} n={2} />}
    <path d="M-28,-50 L28,-50 L22,0 L-22,0 Z" fill={C.white} {...O} />
    <path d="M28,-40 q22,4 2,26" fill="none" {...O} />
  </g>
);

export const Pill: React.FC<{ x: number; y: number; rot?: number; c1?: string; c2?: string; s?: number }> = ({
  x,
  y,
  rot = 0,
  c1 = C.white,
  c2 = C.pink,
  s = 1,
}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <path d="M0,-22 L-30,-22 A22,22 0 0 0 -30,22 L0,22 Z" fill={c1} {...O} />
    <path d="M0,-22 L30,-22 A22,22 0 0 1 30,22 L0,22 Z" fill={c2} {...O} />
  </g>
);

// simple side-view brain
export const Brain: React.FC<{ x: number; y: number; s?: number; fill?: string; dim?: number; highlight?: "right" | "front" | "none" }> = ({
  x,
  y,
  s = 1,
  fill = C.pink,
  dim = 0,
}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path
      d="M-200,20 Q-230,-90 -150,-150 Q-90,-210 0,-196 Q90,-214 160,-160 Q236,-104 214,0 Q206,60 150,80 Q120,120 60,110 Q20,150 -40,120 Q-120,130 -160,90 Q-206,70 -200,20 Z"
      fill={fill}
      {...O}
    />
    <g fill="none" {...O} strokeWidth={4} opacity={0.8}>
      <path d="M-120,-120 Q-80,-80 -120,-30 Q-150,10 -110,50" />
      <path d="M-20,-180 Q-40,-120 0,-90 Q40,-60 10,0 Q-20,50 20,90" />
      <path d="M90,-160 Q60,-110 100,-70 Q140,-30 110,20" />
      <path d="M-170,-30 Q-120,-50 -70,-20" />
      <path d="M40,-30 Q90,-10 160,-40" />
    </g>
    {dim > 0 && (
      <path
        d="M-200,20 Q-230,-90 -150,-150 Q-90,-210 0,-196 Q90,-214 160,-160 Q236,-104 214,0 Q206,60 150,80 Q120,120 60,110 Q20,150 -40,120 Q-120,130 -160,90 Q-206,70 -200,20 Z"
        fill={C.ink}
        opacity={dim}
      />
    )}
    <path d="M60,100 Q70,160 50,200 L100,200 Q110,150 120,95" fill={fill} {...O} />
  </g>
);

// Caption text (title overlay) as HTML
export const Title: React.FC<{
  children: React.ReactNode;
  top?: number;
  size?: number;
  color?: string;
  delay?: number;
  width?: number;
  left?: number;
  align?: "left" | "center";
}> = ({ children, top = 120, size = 64, color = C.ink, delay = 0, width = 1500, left, align = "center" }) => {
  const s = useAppear(delay, 22);
  return (
    <div
      style={{
        position: "absolute",
        top,
        left: left ?? (1920 - width) / 2,
        width,
        textAlign: align,
        fontFamily: T.title,
        lineHeight: 1.2,
        color: THEME.cyber && (color === C.white || color === C.cream) ? C.ink : color,
        textShadow: THEME.cyber ? "0 0 14px rgba(43,224,255,.75), 0 0 34px rgba(255,79,163,.45)" : undefined,
        fontWeight: THEME.cyber ? 700 : 800,
        fontSize: THEME.cyber ? size * 0.82 : size,
        opacity: s,
        transform: `translateY(${(1 - s) * 30}px)`,
      }}
    >
      {children}
    </div>
  );
};

export const Label: React.FC<{
  children: React.ReactNode;
  x: number;
  y: number;
  bg?: string;
  size?: number;
  delay?: number;
}> = ({ children, x, y, bg = C.white, size = 34, delay = 0 }) => {
  const s = useAppear(delay);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        transform: `translate(-50%,-50%) scale(${0.7 + 0.3 * s})`,
        opacity: s,
        background: bg,
        border: THEME.cyber ? `3px solid ${bg === C.yellow ? "#FF4FA3" : "#2BE0FF"}` : `${SW}px solid ${C.ink}`,
        borderRadius: 22,
        padding: "10px 26px",
        fontFamily: T.font,
        fontWeight: 800,
        fontSize: size,
        color: C.ink,
        whiteSpace: "nowrap",
        boxShadow: THEME.cyber ? `0 0 18px rgba(43,224,255,.55), inset 0 0 12px rgba(43,224,255,.25)` : `8px 10px 0 rgba(43,45,74,.18)`,
      }}
    >
      {children}
    </div>
  );
};
