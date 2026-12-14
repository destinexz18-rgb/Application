import React from "react";
import { AbsoluteFill } from "remotion";
import { C, O, Stage, Person, Bubble, Txt, Door, Sun, HeatWaves, Plant, Window, Pop, Rise, Card, Title, Label, fade, lerp } from "./kit";
import { useShot, Ground, Bench, Palm, Building, Lamp, Book, Cloud, Suitcase } from "./props2";

export type SP = { dur: number };

export const MAN = { get top() { return C.white; }, get bottom() { return C.orange; }, shorts: true, hair: "short" as const };
export const WOMAN_B = { get top() { return C.yellow; }, get bottom() { return C.lilac; }, hair: "bob" as const, get hairColor() { return C.brown; } };
export const PARIS_W = { get top() { return C.gray; }, dress: true, hair: "bun" as const, get hairColor() { return C.brown; } };

// 0 — discharge from hospital
export const S00: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const walkX = lerp(f, at(0.25), at(0.85), 860, 1260);
  return (
    <AbsoluteFill>
      <Stage bg={C.blue}>
        <Ground color={C.blueDark} y={880} />
        <Building x={420} y={890} w={1000} h={620} fill={C.cream} rows={2} cols={4} />
        <rect x={840} y={210} width={240} height={70} rx={14} fill={C.white} {...O} />
        <path d="M870,245 h36 M888,227 v36" stroke={C.red} strokeWidth={10} strokeLinecap="round" />
        <Txt x={1000} y={247} size={30}>
          больница
        </Txt>
        <Door x={790} y={890} open={lerp(f, at(0.1), at(0.25), 0, 1)} fill={C.mint} />
        <Person x={walkX} y={900} {...MAN} bandage face="neutral" walk={f > at(0.25) && f < at(0.85)} s={0.82} />
        <Plant x={1500} y={890} />
        <Plant x={330} y={890} s={0.8} />
      </Stage>
    </AbsoluteFill>
  );
};

// 1 — "he knows: he is dead"
export const S01: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.blue}>
        <Ground color={C.blueDark} y={880} />
        <Bench x={960} y={900} w={420} />
        <Person x={960} y={920} {...MAN} bandage pose="sit" face="blank" s={0.9} />
        <Pop delay={at(0.2)} x={0} y={0}>
          <Bubble x={1040} y={220} w={360} h={130} think>
            <Txt x={180} y={66} size={56}>
              Я умер.
            </Txt>
          </Bubble>
        </Pop>
      </Stage>
    </AbsoluteFill>
  );
};

// 2 — mother takes him south; heat
export const S02: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const x = lerp(f, 0, at(0.55), 380, 820);
  const walking = f < at(0.55);
  return (
    <AbsoluteFill>
      <Stage bg={C.peach}>
        <Sun x={1600} y={200} r={110} />
        <Ground color={C.sand} y={820} />
        <Palm x={1450} y={830} s={1.2} />
        <Palm x={180} y={830} s={0.8} />
        <HeatWaves x={300} y={760} n={4} />
        <HeatWaves x={1100} y={760} n={4} />
        <Person x={x} y={930} top={C.pink} dress hair="bun" hairColor={C.grayDark} face="neutral" seed={4} walk={walking} s={0.85} />
        <Suitcase x={x - 100} y={930} />
        <Person x={x + 190} y={930} {...MAN} face={f > at(0.55) ? "blank" : "neutral"} sweat={f > at(0.4)} walk={walking} s={0.88} />
        <Rise delay={at(0.05)}>
          <g>
            <rect x={60} y={60} width={420} height={80} rx={20} fill={C.white} {...O} />
            <Txt x={270} y={102} size={36}>
              южная страна
            </Txt>
          </g>
        </Rise>
        <Pop delay={at(0.62)}>
          <Bubble x={x + 260} y={170} w={500} h={190} think>
            <Txt x={250} y={66} size={46}>
              Здесь жарко.
            </Txt>
            <Txt x={250} y={128} size={46}>
              Значит, это ад.
            </Txt>
          </Bubble>
        </Pop>
      </Stage>
    </AbsoluteFill>
  );
};

// small icons for logic cards
const IconDashedMan = () => (
  <g transform="translate(0 40) scale(0.36)">
    <Person x={0} y={0} {...MAN} face="blank" dashed />
  </g>
);
const IconSun = () => <Sun x={0} y={-60} r={50} />;
const IconFlame = () => (
  <g transform="translate(0 -60)">
    <path d="M0,-80 Q60,-20 40,30 Q30,60 0,60 Q-30,60 -40,30 Q-60,-20 0,-80 Z" fill={C.orange} {...O} />
    <path d="M0,-10 Q24,16 14,40 Q0,52 -14,40 Q-24,16 0,-10 Z" fill={C.yellow} {...O} />
  </g>
);

export const LogicCards: React.FC<{ dur: number; highlightFirst?: boolean; stagger?: number }> = ({ dur, stagger = 0.15 }) => {
  const { at } = useShot(dur);
  const items = [
    { k: "посылка", t: "Я умер.", I: IconDashedMan },
    { k: "наблюдение", t: "Здесь жарко.", I: IconSun },
    { k: "вывод", t: "Значит, это ад.", I: IconFlame },
  ];
  return (
    <>
      {items.map((it, i) => (
        <Rise key={i} delay={at(0.08 + i * stagger)}>
          <Card x={170 + i * 560} y={300} w={460} h={480}>
            <Txt x={230} y={60} size={30} color={C.grayDark}>
              {it.k.toUpperCase()}
            </Txt>
            <g transform="translate(230 260)">
              <it.I />
            </g>
            <Txt x={230} y={410} size={46}>
              {it.t}
            </Txt>
          </Card>
          {i < 2 && <path d={`M${650 + i * 560},540 l50,0 m-16,-16 l16,16 l-16,16`} fill="none" {...O} strokeWidth={7} />}
        </Rise>
      ))}
    </>
  );
};

// 3 — premise, observation, conclusion
export const S03: React.FC<SP> = ({ dur }) => (
  <AbsoluteFill>
    <Stage bg={C.blue}>
      <LogicCards dur={dur} stagger={0.2} />
    </Stage>
  </AbsoluteFill>
);

// 4 — title
export const S04: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const ghost = fade(f, at(0.35), 40);
  return (
    <AbsoluteFill>
      <Stage bg={C.blue}>
        <Ground color={C.blueDark} y={900} />
        <Person x={860} y={960} {...MAN} face="neutral" s={0.95} />
        <g opacity={ghost * 0.8} transform={`translate(${ghost * 40} 0)`}>
          <Person x={1060} y={960} {...MAN} face="blank" s={0.95} dashed top={C.blue} bottom={C.blue} skin={C.blue} hairColor={C.blue} />
        </g>
      </Stage>
      <Title top={90} size={68} width={1760}>
        Человек, который считал себя мёртвым
      </Title>
      <Title top={190} size={40} delay={at(0.2)} color={C.white}>
        синдром Котара
      </Title>
    </AbsoluteFill>
  );
};

// 5 — Paris 1880
export const S05: React.FC<SP> = ({ dur }) => {
  const { at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.sky}>
        <Ground color={C.gray} y={900} />
        <Building x={60} y={910} w={460} h={560} fill={C.cream} rows={4} cols={3} roof />
        <Building x={560} y={910} w={420} h={480} fill={C.sand} rows={3} cols={3} roof />
        <Building x={1020} y={910} w={460} h={600} fill={C.cream} rows={4} cols={3} roof />
        <Building x={1520} y={910} w={380} h={500} fill={C.pink} rows={3} cols={2} roof />
        <Lamp x={990} y={910} />
        <Cloud x={300} y={140} s={0.9} fill={C.white} />
        <Cloud x={1500} y={110} s={0.7} fill={C.white} />
      </Stage>
      <Label x={960} y={1000} size={48} delay={at(0.15)}>
        Париж, 1880 год
      </Label>
    </AbsoluteFill>
  );
};

// 6 — lecture
export const S06: React.FC<SP> = ({ dur }) => {
  const { at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.lilac}>
        <rect x={0} y={760} width={1920} height={320} fill={C.brown} opacity={0.35} />
        <Person x={760} y={880} top={C.white} bottom={C.ink} coat={C.ink} hair="beard" hairColor={C.grayDark} face="neutral" right="hold" seed={5} />
        <g>
          <rect x={620} y={700} width={280} height={240} rx={10} fill={C.brown} {...O} />
          <rect x={600} y={680} width={320} height={40} rx={10} fill={C.orange} {...O} />
        </g>
        {/* audience heads */}
        {[180, 420, 1250, 1500, 1740, 300, 1380, 1620].map((x, i) => (
          <g key={i} transform={`translate(${x} ${i < 5 ? 1180 : 1270}) scale(${i < 5 ? 0.9 : 1})`}>
            <ellipse cx={0} cy={-330} rx={70} ry={74} fill={[C.ink, C.brown, C.yellow, C.grayDark, C.ink, C.brown, C.ink, C.yellow][i]} {...O} />
            <path d="M-90,-250 Q0,-300 90,-250 L90,0 L-90,0 Z" fill={[C.orange, C.mint, C.pink, C.sky, C.green, C.yellow, C.lilac, C.orange][i]} {...O} />
          </g>
        ))}
        <Pop delay={at(0.45)}>
          <g>
            <rect x={1180} y={180} width={360} height={440} rx={20} fill={C.cream} {...O} />
            <rect x={1340} y={620} width={20} height={200} fill={C.brown} {...O} />
            <g transform="translate(1360 600) scale(0.6)">
              <Person x={0} y={0} {...PARIS_W} face="sad" seed={6} />
            </g>
          </g>
        </Pop>
      </Stage>
      <Label x={760} y={120} size={36} delay={at(0.1)}>
        Медико-психологическое общество
      </Label>
      <Label x={1360} y={145} size={34} delay={at(0.55)} bg={C.yellow}>
        пациентка, 43 года
      </Label>
    </AbsoluteFill>
  );
};

// body panel with organs that fade
export const BodyPanel: React.FC<{ fades: number[] }> = ({ fades }) => (
  <g>
    <path
      d="M0,-300 Q-60,-300 -60,-240 Q-60,-180 -30,-170 L-110,-140 Q-130,-130 -130,-100 L-130,60 L-80,60 L-80,240 L80,240 L80,60 L130,60 L130,-100 Q130,-130 110,-140 L30,-170 Q60,-180 60,-240 Q60,-300 0,-300 Z"
      fill={C.white}
      {...O}
      strokeDasharray={fades[3] < 0.5 ? "14 12" : undefined}
    />
    <g opacity={fades[0]}>
      <path d="M-34,-250 Q-40,-290 0,-290 Q40,-290 34,-250 Q30,-220 0,-222 Q-30,-220 -34,-250 Z" fill={C.pink} {...O} strokeWidth={4} />
    </g>
    <g opacity={fades[1]} {...O} strokeWidth={4} fill="none">
      <path d="M0,-200 L0,40 M0,-120 L-60,-40 M0,-120 L60,-40 M0,20 L-40,120 M0,20 L40,120" stroke={C.yellow} strokeWidth={6} />
    </g>
    <g opacity={fades[2]}>
      <path d="M-14,-130 Q-80,-150 -70,-40 Q-60,0 -14,-20 Z" fill={C.pink} {...O} strokeWidth={4} />
      <path d="M14,-130 Q80,-150 70,-40 Q60,0 14,-20 Z" fill={C.pink} {...O} strokeWidth={4} />
      <path d="M0,-80 Q-24,-100 -30,-76 Q-30,-56 0,-36 Q30,-56 30,-76 Q24,-100 0,-80 Z" fill={C.red} {...O} strokeWidth={4} />
    </g>
    <g opacity={fades[3]}>
      <path d="M-50,10 Q-60,60 -10,60 Q40,60 40,90 Q40,120 -20,120 Q-60,124 -50,170 Q-40,200 30,190" fill="none" stroke={C.orange} strokeWidth={18} strokeLinecap="round" />
    </g>
  </g>
);

// 7 — "no brain, nerves, chest, entrails"
export const S07: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const fd = [0, 1, 2, 3].map((i) => 1 - fade(f, at(0.12 + i * 0.15), 20));
  const words = ["мозга", "нервов", "груди", "внутренностей"];
  return (
    <AbsoluteFill>
      <Stage bg={C.lilac}>
        <Person x={520} y={940} {...PARIS_W} face="blank" seed={7} />
        <g transform="translate(1250 560)">
          <BodyPanel fades={fd} />
        </g>
        {words.map((w, i) => (
          <g key={i} opacity={fade(f, at(0.12 + i * 0.15), 10)}>
            <rect x={1500} y={260 + i * 110} width={330} height={80} rx={20} fill={C.white} {...O} />
            <Txt x={1665} y={302 + i * 110} size={34}>
              {"нет " + w}
            </Txt>
          </g>
        ))}
      </Stage>
      <Title top={70} size={52} delay={at(0.75)}>
        «Только кожа и кости»
      </Title>
    </AbsoluteFill>
  );
};

// 8 — eternal
export const S08: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.lilac}>
        <Person x={620} y={940} {...PARIS_W} face="neutral" seed={7} />
        <Pop delay={at(0.1)}>
          <Bubble x={760} y={180} w={560} h={240} think>
            <path
              d={`M180,120 C180,60 260,60 280,120 C300,180 380,180 380,120 C380,60 300,60 280,120 C260,180 180,180 180,120 Z`}
              fill="none"
              {...O}
              strokeWidth={14}
              transform={`translate(0 0)`}
            />
          </Bubble>
        </Pop>
        {/* hourglass with frozen sand */}
        <Pop delay={at(0.4)}>
          <g transform="translate(1500 700)">
            <rect x={-110} y={-230} width={220} height={24} rx={8} fill={C.brown} {...O} />
            <rect x={-110} y={206} width={220} height={24} rx={8} fill={C.brown} {...O} />
            <path d="M-80,-206 L80,-206 Q80,-60 10,0 Q80,60 80,206 L-80,206 Q-80,60 -10,0 Q-80,-60 -80,-206 Z" fill={C.white} {...O} />
            <path d="M-56,-150 L56,-150 Q40,-60 0,-20 Q-40,-60 -56,-150 Z" fill={C.yellow} {...O} strokeWidth={4} />
            <Txt x={0} y={290} size={34} color={C.ink}>
              время стоит
            </Txt>
          </g>
        </Pop>
      </Stage>
      <Title top={880} size={46} delay={at(0.55)}>
        «Я не могу умереть»
      </Title>
    </AbsoluteFill>
  );
};

// 9 — naming: 1880 → 1882
export const S09: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const p = fade(f, at(0.1), 30);
  return (
    <AbsoluteFill>
      <Stage bg={C.cream}>
        <path d="M300,560 L1620,560" {...O} strokeWidth={6} strokeDasharray="4 18" opacity={p} />
        <Pop delay={at(0.05)}>
          <g>
            <circle cx={500} cy={560} r={26} fill={C.orange} {...O} />
            <Txt x={500} y={480} size={58}>
              1880
            </Txt>
            <Txt x={500} y={640} size={34} color={C.grayDark}>
              доклад
            </Txt>
          </g>
        </Pop>
        <Pop delay={at(0.25)}>
          <g>
            <circle cx={1000} cy={560} r={26} fill={C.blue} {...O} />
            <Txt x={1000} y={480} size={58}>
              1882
            </Txt>
          </g>
        </Pop>
        <Rise delay={at(0.3)}>
          <Card x={760} y={650} w={480} h={200} fill={C.white}>
            <Txt x={240} y={70} size={40} weight={800}>
              délire des négations
            </Txt>
            <Txt x={240} y={140} size={36} color={C.grayDark}>
              «бред отрицания»
            </Txt>
          </Card>
        </Rise>
        <Pop delay={at(0.62)}>
          <g>
            <circle cx={1450} cy={560} r={26} fill={C.green} {...O} />
            <Txt x={1450} y={480} size={46}>
              позже
            </Txt>
          </g>
        </Pop>
      </Stage>
      <Label x={1450} y={700} size={42} delay={at(0.66)} bg={C.yellow}>
        синдром Котара
      </Label>
    </AbsoluteFill>
  );
};

// 10 — three denials cards
export const S10: React.FC<SP> = ({ dur }) => {
  const { at } = useShot(dur);
  const items = [
    { t: "У меня нет органов", k: "тело" },
    { t: "Меня нет", k: "существование" },
    { t: "Я умер", k: "смерть" },
  ];
  return (
    <AbsoluteFill>
      <Stage bg={C.blue}>
        {items.map((it, i) => (
          <Rise key={i} delay={at(0.3 + i * 0.18)}>
            <Card x={170 + i * 560} y={220} w={460} h={640}>
              <Txt x={230} y={60} size={28} color={C.grayDark}>
                {it.k.toUpperCase()}
              </Txt>
              <g transform="translate(230 520) scale(0.62)">
                {i === 0 && (
                  <g>
                    <Person x={0} y={0} {...WOMAN_B} face="blank" seed={8} />
                  </g>
                )}
                {i === 1 && <Person x={0} y={0} {...MAN} face="blank" dashed top={C.white} bottom={C.white} skin={C.white} hairColor={C.gray} />}
                {i === 2 && <Person x={0} y={0} top={C.mint} bottom={C.ink} hair="curly" face="blank" seed={9} />}
              </g>
              <Txt x={230} y={585} size={40}>
                {"«" + it.t + "»"}
              </Txt>
            </Card>
          </Rise>
        ))}
      </Stage>
      <Title top={80} size={56} delay={at(0.05)} color={C.white}>
        Одна тема — отрицание
      </Title>
    </AbsoluteFill>
  );
};

// 11 — stats bars
export const S11: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const rows = [
    { k: "депрессия", v: 89, c: C.lilac },
    { k: "бред, связанный с телом", v: 86, c: C.pink },
    { k: "бред о существовании", v: 69, c: C.orange },
    { k: "идеи бессмертия", v: 55, c: C.yellow },
  ];
  return (
    <AbsoluteFill>
      <Stage bg={C.cream}>
        {rows.map((r, i) => {
          const p = lerp(f, at(0.22 + i * 0.16), at(0.22 + i * 0.16) + 40, 0, 1);
          const y = 300 + i * 150;
          return (
            <g key={i}>
              <Txt x={160} y={y} size={40} anchor="start">
                {r.k}
              </Txt>
              <rect x={760} y={y - 38} width={1000} height={76} rx={38} fill={C.white} {...O} />
              <rect x={760} y={y - 38} width={Math.max(76, 1000 * (r.v / 100) * p)} height={76} rx={38} fill={r.c} {...O} />
              <Txt x={760 + Math.max(76, 1000 * (r.v / 100) * p) - 60} y={y + 2} size={40} opacity={p}>
                {String(Math.round(r.v * p))}
              </Txt>
            </g>
          );
        })}
        <Txt x={960} y={940} size={30} color={C.grayDark}>
          Berrios & Luque, 1995 · опубликованные случаи с 1880 года
        </Txt>
      </Stage>
      <Title top={90} size={52} delay={at(0.03)}>
        Из 100 описанных случаев
      </Title>
    </AbsoluteFill>
  );
};

// 12 — only journal cases
export const S12: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const mx = lerp(f, at(0.1), at(0.8), 560, 760);
  return (
    <AbsoluteFill>
      <Stage bg={C.cream}>
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <rect key={i} x={480 + (i % 2) * 14} y={760 - i * 60} width={460} height={56} rx={10} fill={[C.lilac, C.pink, C.yellow, C.mint, C.orange, C.sky][i]} {...O} />
        ))}
        <g transform={`translate(${mx} 420)`}>
          <circle r={120} fill={C.white} opacity={0.5} {...O} strokeWidth={10} />
          <path d="M84,84 L180,180" {...O} strokeWidth={28} />
        </g>
        <g opacity={0.5}>
          {Array.from({ length: 24 }).map((_, i) => (
            <g key={i} transform={`translate(${1150 + (i % 6) * 110} ${360 + Math.floor(i / 6) * 130})`}>
              <circle cy={-30} r={22} fill={C.gray} {...O} strokeWidth={3} />
              <path d="M-30,30 Q0,-10 30,30 Z" fill={C.gray} {...O} strokeWidth={3} />
            </g>
          ))}
        </g>
      </Stage>
      <Label x={710} y={900} size={36} delay={at(0.1)}>
        случаи из журналов
      </Label>
      <Label x={1430} y={900} size={36} delay={at(0.45)} bg={C.gray}>
        не все люди с депрессией
      </Label>
    </AbsoluteFill>
  );
};

// 13 — rare: dot grids
const DotGrid: React.FC<{ n: number; hits: number; x: number; y: number; cols: number; gap: number; p: number }> = ({ n, hits, x, y, cols, gap, p }) => (
  <g transform={`translate(${x} ${y})`}>
    {Array.from({ length: n }).map((_, i) => {
      const hit = i === Math.floor(n * 0.37) || (hits > 1 && (i === Math.floor(n * 0.61) || i === Math.floor(n * 0.82)));
      return <circle key={i} cx={(i % cols) * gap} cy={Math.floor(i / cols) * gap} r={hit ? gap * 0.55 : gap * 0.3} fill={hit ? C.orange : C.white} opacity={hit ? p : 0.75} stroke={hit ? C.ink : "none"} strokeWidth={3} />;
    })}
  </g>
);
export const S13: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.blueDark}>
        <g opacity={fade(f, at(0.12), 20)}>
          <DotGrid n={479} hits={3} x={140} y={260} cols={24} gap={30} p={fade(f, at(0.3), 15)} />
        </g>
        <g opacity={fade(f, at(0.48), 20)}>
          <DotGrid n={842} hits={1} x={1010} y={260} cols={30} gap={25} p={fade(f, at(0.62), 15)} />
        </g>
      </Stage>
      <Label x={490} y={180} size={34} delay={at(0.2)}>
        психиатрические пациенты: 3 из 479
      </Label>
      <Label x={1380} y={180} size={34} delay={at(0.55)}>
        неврологические: 1 из 842
      </Label>
      <Title top={950} size={40} delay={at(0.8)} color={C.white}>
        Сколько таких людей в мире — неизвестно
      </Title>
    </AbsoluteFill>
  );
};

// 14 — DSM / ICD
export const S14: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const typed = "синдром Котара";
  const n = Math.floor(lerp(f, at(0.25), at(0.5), 0, typed.length));
  return (
    <AbsoluteFill>
      <Stage bg={C.mint}>
        <Rise delay={0}>
          <Book x={520} y={180} fill={C.lilac} title="DSM-5" />
        </Rise>
        <Rise delay={8}>
          <Book x={1100} y={180} fill={C.orange} title="МКБ-10" />
        </Rise>
        <g>
          <rect x={560} y={700} width={800} height={96} rx={48} fill={C.white} {...O} />
          <circle cx={630} cy={746} r={22} fill="none" {...O} />
          <path d="M646,762 l20,20" {...O} />
          <Txt x={690} y={750} size={40} anchor="start">
            {typed.slice(0, n)}
          </Txt>
        </g>
      </Stage>
      <Label x={960} y={880} size={38} delay={at(0.55)} bg={C.yellow}>
        нет отдельной рубрики
      </Label>
    </AbsoluteFill>
  );
};

// 15/16 — depression cloud
export const S15: React.FC<SP & { word?: boolean }> = ({ dur, word }) => {
  const { at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.night}>
        <Ground color={C.blueDark} y={880} />
        <Bench x={960} y={900} w={420} />
        <Person x={960} y={920} {...WOMAN_B} pose="sit" face="sad" s={0.9} seed={10} />
        <Pop delay={word ? 0 : at(0.2)}>
          <Cloud x={960} y={330} s={1.4} rain />
        </Pop>
      </Stage>
      {word && (
        <Title top={70} size={72} color={C.white}>
          Депрессия
        </Title>
      )}
    </AbsoluteFill>
  );
};
