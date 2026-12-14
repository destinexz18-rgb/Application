import React from "react";
import { AbsoluteFill } from "remotion";
import { C, O, Stage, Person, Bubble, Txt, Door, Sun, HeatWaves, Plant, Window, Pop, Rise, Card, Title, Label, fade, lerp, Bed, LyingHead, Pill, Brain, Zig } from "./kit";
import { useShot, Ground, Bench, Building, Kidney, Monitor, DialysisMachine, Table, Suitcase } from "./props2";
import { MAN, WOMAN_B, SP } from "./scenesA";

const HUSB = { get top() { return C.green; }, get bottom() { return C.dark; }, hair: "beard" as const, get hairColor() { return C.dark; } };
const DAUGHTER = { get top() { return C.pink; }, get bottom() { return C.sky; }, hair: "long" as const, get hairColor() { return C.yellow; } };
export const DOC = { get top() { return C.sky; }, get bottom() { return C.dark; }, get coat() { return C.white; }, hair: "curly" as const, glasses: true };
export const PAT_C = { get top() { return C.mint; }, get bottom() { return C.blueDark; }, hair: "long" as const, get hairColor() { return C.dark; } };

const SmellLines: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  <g transform={`translate(${x} ${y})`}>
    <HeatWaves x={0} y={0} n={3} color={C.green} />
  </g>
);

// 17 — woman 53, family calls, hospital
export const S17: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const phase2 = f > at(0.5);
  return (
    <AbsoluteFill>
      {!phase2 ? (
        <Stage bg={C.night}>
          <Window x={1450} y={160} w={300} h={340} sky={C.blueDark}>
            <circle cx={220} cy={80} r={36} fill={C.yellow} {...O} />
          </Window>
          <Ground color={C.blueDark} y={880} />
          <Suitcase x={220} y={900} />
          <Person x={520} y={920} {...WOMAN_B} face="blank" s={0.85} seed={11} />
          <Person x={880} y={920} {...HUSB} right="phone" face="worried" s={0.9} seed={12} />
          <Person x={1150} y={920} {...DAUGHTER} face="worried" s={0.78} seed={13} />
          <Zig x={890} y={400} />
        </Stage>
      ) : (
        <Stage bg={C.night}>
          <rect x={0} y={760} width={1920} height={320} fill={C.blueDark} opacity={0.5} />
          <Window x={1500} y={160} w={280} h={320} sky={C.blueDark} />
          <Bed x={560} y={920} blanket={C.lilac}>
            <LyingHead x={95} y={-150} face="blank" hair="bob" hairColor={C.brown} />
          </Bed>
          <SmellLines x={420} y={720} />
          <Pop delay={at(0.62)}>
            <Bubble x={720} y={260} w={480} h={200} tail="left">
              <Txt x={240} y={70} size={48}>
                Я мертва.
              </Txt>
              <Txt x={240} y={138} size={36} color={C.grayDark}>
                Пахнет гниением.
              </Txt>
            </Bubble>
          </Pop>
        </Stage>
      )}
      <Label x={330} y={110} size={38} delay={0}>
        53 года
      </Label>
      {!phase2 && (
        <Label x={760} y={110} size={34} delay={at(0.12)} bg={C.yellow}>
          недавно переехала
        </Label>
      )}
    </AbsoluteFill>
  );
};

// 18 — doctors vs family
export const S18: React.FC<SP> = ({ dur }) => {
  const { at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.blue}>
        <rect x={0} y={760} width={1920} height={320} fill={C.blueDark} opacity={0.45} />
        <Person x={330} y={940} {...DOC} face="neutral" right="hold" s={0.9} seed={14} />
        <Bed x={650} y={940} blanket={C.lilac}>
          <LyingHead x={95} y={-150} face="blank" hair="bob" hairColor={C.brown} />
        </Bed>
        <Person x={1450} y={940} {...HUSB} face="sad" s={0.9} seed={12} />
        <Person x={1680} y={940} {...DAUGHTER} face="worried" left="hold" s={0.8} seed={13} />
        <Pop delay={at(0.45)}>
          <Bubble x={760} y={330} w={340} h={120} tail="left">
            <Txt x={170} y={62} size={44}>
              Меня нет.
            </Txt>
          </Bubble>
        </Pop>
      </Stage>
      <Label x={330} y={240} size={36} delay={at(0.05)}>
        врачи: депрессия
      </Label>
      <Label x={1560} y={240} size={36} delay={at(0.35)} bg={C.yellow}>
        семья: она здесь, говорит с нами
      </Label>
    </AbsoluteFill>
  );
};

// 19 — conditions chips
export const S19: React.FC<SP> = ({ dur }) => {
  const { at } = useShot(dur);
  const chips: [string, number, number, string?][] = [
    ["депрессия", 960, 200, C.yellow],
    ["шизофрения", 420, 330],
    ["биполярное расстройство", 1440, 330],
    ["послеродовая депрессия", 420, 520],
    ["деменция", 1500, 520],
    ["энцефалит", 380, 720],
    ["инсульт", 1540, 720],
    ["травма мозга", 960, 900, C.orange],
  ];
  return (
    <AbsoluteFill>
      <Stage bg={C.mint}>
        <Brain x={960} y={560} s={1.1} />
      </Stage>
      {chips.map(([t, x, y, bg], i) => (
        <Label key={i} x={x} y={y} size={36} delay={i === 0 ? 0 : at(0.12 + i * 0.08)} bg={bg ?? C.white}>
          {t}
        </Label>
      ))}
    </AbsoluteFill>
  );
};

// 20 — stages hypothesis
export const S20: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const px = lerp(f, at(0.3), at(0.55), 520, 1100);
  const py = f < at(0.42) ? 880 : 640;
  return (
    <AbsoluteFill>
      <Stage bg={C.cream}>
        <rect x={300} y={880} width={1320} height={200} fill={C.sand} {...O} />
        <rect x={860} y={640} width={760} height={240} fill={C.lilac} {...O} strokeDasharray="16 12" />
        <rect x={1240} y={400} width={380} height={240} fill={C.pink} {...O} strokeDasharray="16 12" />
        <Person x={px} y={py} {...WOMAN_B} face="sad" s={0.5} walk={f > at(0.3) && f < at(0.55)} seed={15} />
      </Stage>
      <Label x={560} y={960} size={32} delay={at(0.1)}>
        подавленность, страх за здоровье
      </Label>
      <Label x={1240} y={720} size={32} delay={at(0.4)}>
        бред отрицания
      </Label>
      <Label x={1430} y={480} size={32} delay={at(0.5)}>
        бессмертия
      </Label>
      <Title top={110} size={48} delay={at(0.7)}>
        Гипотеза, построенная на одном случае
      </Title>
    </AbsoluteFill>
  );
};

// 21 — causes converge
export const S21: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const p = lerp(f, 0, at(0.5), 0, 1);
  const src = [
    [200, 200],
    [200, 540],
    [200, 880],
    [1720, 200],
    [1720, 540],
    [1720, 880],
  ];
  return (
    <AbsoluteFill>
      <Stage bg={C.blue}>
        {src.map(([x, y], i) => (
          <g key={i}>
            <circle cx={x} cy={y} r={30} fill={[C.yellow, C.pink, C.orange, C.mint, C.lilac, C.sky][i]} {...O} />
            <path d={`M${x},${y} L${x + (960 - x) * p * 0.8},${y + (540 - y) * p * 0.8}`} {...O} strokeWidth={7} />
          </g>
        ))}
        <Pop delay={at(0.45)}>
          <Bubble x={760} y={460} w={400} h={140} tail="none">
            <Txt x={200} y={72} size={56}>
              Я мёртв
            </Txt>
          </Bubble>
        </Pop>
      </Stage>
    </AbsoluteFill>
  );
};

// 22 — kidney
export const S22: React.FC<SP> = ({ dur }) => (
  <AbsoluteFill>
    <Stage bg={C.mint}>
      <Kidney x={900} y={560} s={1.8} />
    </Stage>
    <Title top={110} size={56}>
      Другой орган
    </Title>
  </AbsoluteFill>
);

// 23 — two patients 2007
export const S23: React.FC<SP> = ({ dur }) => {
  const { at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.sky}>
        <Ground color={C.white} y={880} />
        <Kidney x={340} y={680} s={0.45} mood="tired" />
        <Kidney x={1140} y={680} s={0.45} mood="tired" />
        <Person x={560} y={930} {...PAT_C} face="neutral" right="hold" s={0.85} seed={16} />
        <Person x={1360} y={930} top={C.orange} bottom={C.ink} hair="short" hairColor={C.grayDark} face="neutral" left="hold" s={0.85} seed={17} />
        <Pill x={540} y={700} rot={20} />
        <Pill x={1380} y={700} rot={-20} c2={C.yellow} />
        <Pop delay={at(0.65)}>
          <Bubble x={640} y={330} w={280} h={100} think>
            <Txt x={140} y={52} size={40}>
              я мёртв
            </Txt>
          </Bubble>
        </Pop>
        <Pop delay={at(0.7)}>
          <Bubble x={1440} y={330} w={280} h={100} think>
            <Txt x={140} y={52} size={40}>
              я мёртв
            </Txt>
          </Bubble>
        </Pop>
      </Stage>
      <Label x={960} y={90} size={38} delay={at(0.05)} bg={C.yellow}>
        Швеция, 2007 · почечная недостаточность
      </Label>
      <Label x={960} y={190} size={32} delay={at(0.3)}>
        противовирусный препарат: ацикловир / валацикловир
      </Label>
    </AbsoluteFill>
  );
};

// 24 — accumulation: kidney -> blood -> brain
export const S24: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const fill = lerp(f, at(0.2), at(0.75), 0.1, 1);
  const n = Math.floor(6 + fill * 40);
  return (
    <AbsoluteFill>
      <Stage bg={C.cream}>
        <Kidney x={250} y={560} s={0.9} mood="tired" />
        <rect x={460} y={500} width={900} height={120} rx={60} fill={C.pink} {...O} />
        {Array.from({ length: n }).map((_, i) => {
          const xx = 500 + ((i * 97 + f * 2) % 820);
          const yy = 530 + ((i * 53) % 60);
          return <circle key={i} cx={xx} cy={yy} r={11} fill={C.yellow} {...O} strokeWidth={3} />;
        })}
        <Brain x={1600} y={520} s={0.9} />
        <path d="M1365,560 l60,0 m-18,-18 l18,18 l-18,18" fill="none" {...O} strokeWidth={6} />
        {/* gauge */}
        <g transform="translate(910 880)">
          <rect x={-300} y={-30} width={600} height={60} rx={30} fill={C.white} {...O} />
          <rect x={-300} y={-30} width={600 * fill} height={60} rx={30} fill={C.orange} {...O} />
          <path d="M-120,-50 L-120,50" {...O} strokeWidth={6} strokeDasharray="8 8" />
          <Txt x={-120} y={-80} size={28} color={C.grayDark}>
            норма
          </Txt>
        </g>
      </Stage>
      <Label x={910} y={400} size={34} delay={at(0.1)}>
        вещество, в которое превращается препарат
      </Label>
      <Label x={1600} y={830} size={30} delay={at(0.8)} bg={C.yellow}>
        связь с симптомами — гипотеза
      </Label>
    </AbsoluteFill>
  );
};

// 25 — dialysis
export const S25: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.white}>
        <rect x={0} y={800} width={1920} height={280} fill={C.mint} opacity={0.6} />
        <DialysisMachine x={1100} y={900} />
        <path d="M1140,560 Q1000,520 940,620" fill="none" stroke={C.red} strokeWidth={8} />
        <path d="M1160,600 Q1030,640 960,660" fill="none" stroke={C.sky} strokeWidth={8} />
        <rect x={700} y={700} width={320} height={60} rx={20} fill={C.lilac} {...O} />
        <Person x={860} y={920} {...PAT_C} pose="sit" face={f > at(0.6) ? "smile" : "neutral"} s={0.9} seed={16} />
        <Window x={300} y={180} w={300} h={340} />
      </Stage>
      <Label x={960} y={110} size={38} delay={at(0.05)}>
        гемодиализ: кровь очищает аппарат
      </Label>
    </AbsoluteFill>
  );
};

// 26 — two doors
export const S26: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.cream}>
        <rect x={0} y={880} width={1920} height={200} fill={C.sand} {...O} />
        <Door x={520} y={890} fill={C.gray} label="Психиатрия" />
        <Door x={1140} y={890} fill={C.mint} label="Диализ" open={lerp(f, at(0.3), at(0.45), 0, 0.6)} light={C.yellow} />
        <g opacity={fade(f, at(0.35), 15)}>
          <path d={`M1000,990 L1240,990 m-30,-26 l30,26 l-30,26`} fill="none" {...O} strokeWidth={8} />
        </g>
      </Stage>
      <Label x={960} y={110} size={34} delay={at(0.05)}>
        вывод авторов, 2007
      </Label>
      <Label x={960} y={210} size={34} delay={at(0.65)} bg={C.yellow}>
        обзор 2022 года: диализ и снижение дозы
      </Label>
    </AbsoluteFill>
  );
};

// 27 — rare complication; physical cause
export const S27: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const ph2 = f > at(0.45);
  return (
    <AbsoluteFill>
      <Stage bg={ph2 ? C.blue : C.cream}>
        {!ph2 ? (
          <g>
            <Kidney x={960} y={600} s={1.2} />
          </g>
        ) : (
          <g>
            <Brain x={900} y={600} s={1.2} />
            <g transform={`translate(${1150 + Math.sin(f / 20) * 30} 520)`}>
              <circle r={110} fill={C.white} opacity={0.45} {...O} strokeWidth={10} />
              <path d="M78,78 L160,160" {...O} strokeWidth={26} />
            </g>
          </g>
        )}
      </Stage>
      {!ph2 ? (
        <>
          <Title top={110} size={46}>
            Редкое осложнение при нарушенной работе почек
          </Title>
          <Title top={890} size={40} delay={20}>
            Дозу препарата подбирает врач
          </Title>
        </>
      ) : (
        <Title top={100} size={52} color={C.white}>
          У мысли «я мёртв» может быть физическая причина
        </Title>
      )}
    </AbsoluteFill>
  );
};

// face-feeling lines used in Capgras scene
const FeelLines: React.FC<{ f: number; s: number; e: number }> = ({ f, s, e }) => {
  const fadeOut = 1 - fade(f, e, 40);
  return (
    <g>
      <path d="M760,400 C860,400 900,300 1000,300 L1100,300" fill="none" stroke={C.yellow} strokeWidth={10} strokeLinecap="round" opacity={fade(f, s, 20)} />
      <path d="M760,400 C860,400 900,500 1000,500 L1100,500" fill="none" stroke={C.pink} strokeWidth={10} strokeLinecap="round" strokeDasharray="4 18" opacity={fade(f, s, 20) * (0.15 + 0.85 * fadeOut)} />
    </g>
  );
};

// 28 — Capgras
export const S28: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.blue}>
        <Ground color={C.blueDark} y={900} />
        <Person x={500} y={950} {...MAN} face={f > at(0.6) ? "worried" : "neutral"} s={0.95} seed={18} />
        <Person x={1450} y={950} top={C.pink} dress hair="bob" hairColor={C.brown} face="smile" s={0.9} seed={19} flip />
        <FeelLines f={f} s={at(0.15)} e={at(0.4)} />
      </Stage>
      <Label x={1220} y={300} size={34} delay={at(0.15)} bg={C.yellow}>
        узнаю
      </Label>
      <div style={{ opacity: 1 - fade(f, at(0.4), 40) * 0.75 }}>
        <Label x={1220} y={500} size={34} delay={at(0.2)}>
          чувствую
        </Label>
      </div>
      <Label x={560} y={150} size={44} delay={at(0.7)}>
        «Это не она. Это двойник»
      </Label>
      <Title top={1000} size={30} color={C.white}>
        синдром Капгра
      </Title>
    </AbsoluteFill>
  );
};

// 29 — 1993: self vs others
export const S29: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const ph2 = f > at(0.55);
  return (
    <AbsoluteFill>
      {!ph2 ? (
        <Stage bg={C.lilac}>
          <Ground color={C.blueDark} y={900} />
          <Person x={960} y={950} top={C.orange} bottom={C.ink} hair="short" hairColor={C.brown} face="worried" s={0.95} seed={20} />
          <Pop delay={at(0.1)}>
            <Bubble x={300} y={250} w={420} h={130} think tail="right">
              <Txt x={210} y={66} size={44}>
                я мёртв
              </Txt>
            </Bubble>
          </Pop>
          <Pop delay={at(0.25)}>
            <Bubble x={1200} y={250} w={460} h={130} think tail="left">
              <Txt x={230} y={66} size={44}>
                их подменили
              </Txt>
            </Bubble>
          </Pop>
          <Txt x={510} y={470} size={30} color={C.ink}>
            сначала · депрессия
          </Txt>
          <Txt x={1430} y={470} size={30} color={C.ink}>
            потом · страх преследования
          </Txt>
        </Stage>
      ) : (
        <Stage bg={C.cream}>
          <rect x={0} y={0} width={960} height={1080} fill={C.lilac} />
          <rect x={960} y={0} width={960} height={1080} fill={C.mint} />
          <path d="M960,0 L960,1080" {...O} />
          <Person x={480} y={980} top={C.orange} bottom={C.ink} hair="short" hairColor={C.brown} face="sad" left="chest" s={0.85} seed={20} />
          <Person x={1300} y={980} top={C.orange} bottom={C.ink} hair="short" hairColor={C.brown} face="worried" right="point" s={0.85} seed={21} />
          <g opacity={0.5}>
            <Person x={1700} y={980} top={C.gray} bottom={C.gray} hair="bob" hairColor={C.grayDark} face="blank" s={0.75} seed={22} dashed />
          </g>
        </Stage>
      )}
      {!ph2 ? (
        <Title top={830} size={40} delay={at(0.35)}>
          Знакомое перестаёт ощущаться знакомым
        </Title>
      ) : (
        <>
          <Label x={480} y={140} size={38} delay={at(0.6)}>
            в себе: «изменился я, я мёртв»
          </Label>
          <Label x={1440} y={140} size={38} delay={at(0.78)}>
            в других: «их подменили»
          </Label>
        </>
      )}
      <Label x={960} y={70} size={34} delay={0} bg={C.yellow}>
        1993
      </Label>
    </AbsoluteFill>
  );
};

// 30 — world drains of color
export const S30: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const sat = lerp(f, at(0.15), at(0.6), 1, 0.05);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", inset: 0, filter: `saturate(${sat})` }}>
        <Stage bg={C.sky}>
          <Building x={40} y={880} w={420} h={520} fill={C.pink} rows={3} cols={3} />
          <Building x={500} y={880} w={380} h={420} fill={C.yellow} rows={2} cols={3} />
          <Building x={1400} y={880} w={480} h={560} fill={C.mint} rows={3} cols={3} />
          <Ground color={C.gray} y={880} />
          <Plant x={980} y={900} s={1.2} />
          <Person x={1150} y={960} {...MAN} face="neutral" s={0.8} seed={23} />
          <Person x={760} y={960} top={C.orange} bottom={C.ink} hair="curly" face="smile" s={0.75} seed={24} walk />
          <Person x={1650} y={960} top={C.pink} dress hair="long" hairColor={C.yellow} face="smile" s={0.72} seed={25} flip />
        </Stage>
      </div>
      <Label x={960} y={110} size={36} delay={at(0.05)}>
        гипотеза Рамачандрана: крайняя форма Капгра
      </Label>
      <Label x={960} y={210} size={34} delay={at(0.72)} bg={C.yellow}>
        это гипотеза, доказанной она не считается
      </Label>
    </AbsoluteFill>
  );
};

// 31 — two-factor model
export const S31: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const tx = lerp(f, at(0.55), at(0.85), 470, 1560);
  return (
    <AbsoluteFill>
      <Stage bg={C.cream}>
        <Rise delay={at(0.15)}>
          <Card x={200} y={330} w={540} h={420} fill={C.lilac}>
            <Txt x={270} y={60} size={30} color={C.ink}>
              ФАКТОР 1
            </Txt>
            <Txt x={270} y={140} size={48}>
              необычный опыт
            </Txt>
            <g transform="translate(270 300)">
              <path d="M-80,0 q20,-40 40,0 t40,0 t40,0 t40,0" fill="none" {...O} strokeWidth={7} />
            </g>
          </Card>
        </Rise>
        <Rise delay={at(0.35)}>
          <Card x={1000} y={330} w={540} h={420} fill={C.mint}>
            <Txt x={270} y={60} size={30} color={C.ink}>
              ФАКТОР 2
            </Txt>
            <Txt x={270} y={140} size={48}>
              сбой проверки
            </Txt>
            {/* open filter */}
            <g transform="translate(270 300)">
              <path d="M-120,-60 L120,-60 L40,30 L40,90 L-40,90 L-40,30 Z" fill={C.white} {...O} />
              <path d="M-40,30 L40,30" {...O} strokeDasharray="6 10" />
            </g>
          </Card>
        </Rise>
        <path d="M760,540 l200,0 m-24,-24 l24,24 l-24,24" fill="none" {...O} strokeWidth={8} />
        <g opacity={fade(f, at(0.55), 10)}>
          <Bubble x={tx} y={170} w={300} h={100} tail="none">
            <Txt x={150} y={52} size={42}>
              я мёртв
            </Txt>
          </Bubble>
        </g>
      </Stage>
      <Label x={470} y={860} size={32} delay={at(0.25)}>
        задаёт содержание
      </Label>
      <Label x={1270} y={860} size={32} delay={at(0.75)} bg={C.yellow}>
        связывают с правой лобной корой
      </Label>
      <Title top={950} size={30} delay={at(0.05)} color={C.grayDark}>
        двухфакторная модель бреда
      </Title>
    </AbsoluteFill>
  );
};

// 32 — body model (Gerrans)
export const S32: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const pulse = 0.5 + 0.5 * Math.sin(f / 6);
  const off = fade(f, at(0.4), 40);
  return (
    <AbsoluteFill>
      <Stage bg={C.blue}>
        <Person x={960} y={960} {...MAN} face="blank" s={1.05} seed={26} />
        <g opacity={1 - off * 0.85}>
          <path d="M960,520 m0,20 c-20,-30 -60,-10 -40,20 l40,40 l40,-40 c20,-30 -20,-50 -40,-20 Z" fill={C.red} {...O} transform={`translate(0 0) scale(1)`} opacity={0.6 + 0.4 * pulse} />
          {[0, 1, 2].map((i) => (
            <circle key={i} cx={960} cy={560} r={70 + i * 50 + pulse * 10} fill="none" stroke={C.white} strokeWidth={4} opacity={0.5 - i * 0.15} strokeDasharray="10 12" />
          ))}
        </g>
      </Stage>
      <Label x={960} y={110} size={36} delay={at(0.05)}>
        Джерранс: сбой модели собственного тела
      </Label>
    </AbsoluteFill>
  );
};

// 33 — PET
export const S33: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const dim = lerp(f, at(0.2), at(0.45), 0, 1);
  return (
    <AbsoluteFill>
      <Stage bg={C.night}>
        <g transform="translate(960 560) scale(1.4)">
          <Brain x={0} y={0} fill={C.orange} />
          <g opacity={dim * 0.55}>
            <ellipse cx={-120} cy={-60} rx={70} ry={80} fill={C.ink} />
            <ellipse cx={40} cy={-140} rx={90} ry={50} fill={C.ink} />
            <ellipse cx={130} cy={-40} rx={60} ry={70} fill={C.ink} />
          </g>
        </g>
      </Stage>
      <Label x={960} y={110} size={36} delay={at(0.05)}>
        2013 · ПЭТ · один пациент, 48 лет
      </Label>
      <Label x={960} y={930} size={34} delay={at(0.5)} bg={C.yellow}>
        Один пациент. Сильная лекарственная нагрузка.
      </Label>
      <Title top={1000} size={30} delay={at(0.75)} color={C.white}>
        Общих выводов из такого снимка не сделать
      </Title>
    </AbsoluteFill>
  );
};

// 34 — man's injury: both links
export const S34: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.peach}>
        <Person x={420} y={980} {...MAN} bandage face="blank" s={0.95} seed={27} />
        <g transform="translate(1080 470) scale(1.0)">
          <Brain x={0} y={0} fill={C.pink} />
          <g opacity={fade(f, at(0.12), 20)}>
            <ellipse cx={-130} cy={-40} rx={90} ry={110} fill={C.orange} opacity={0.75} {...O} strokeDasharray="10 10" />
          </g>
        </g>
        <Rise delay={at(0.55)}>
          <Card x={860} y={760} w={420} h={130} fill={C.white}>
            <Txt x={210} y={66} size={40}>
              чувство ✕
            </Txt>
          </Card>
          <Card x={1340} y={760} w={420} h={130} fill={C.white}>
            <Txt x={210} y={66} size={40}>
              проверка ✕
            </Txt>
          </Card>
        </Rise>
      </Stage>
      <Label x={940} y={130} size={34} delay={at(0.12)}>
        правое полушарие, лобные доли
      </Label>
      <Label x={1520} y={260} size={30} delay={at(0.35)} bg={C.yellow}>
        трудно узнавать людей
      </Label>
    </AbsoluteFill>
  );
};
