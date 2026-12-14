import React from "react";
import { AbsoluteFill } from "remotion";
import { C, O, Stage, Person, Bubble, Txt, Door, Sun, HeatWaves, Plant, Window, Pop, Rise, Card, Title, Label, fade, lerp, Bed, LyingHead, Pill, Brain, Cup, T } from "./kit";
import { useShot, Ground, Bench, BenchFront, Palm, Kidney, Monitor, Table, Bird, Cloud } from "./props2";
import { MAN, WOMAN_B, SP } from "./scenesA";
import { DOC, PAT_C } from "./scenesB";

const HUSB = { get top() { return C.green; }, get bottom() { return C.dark; }, hair: "beard" as const, get hairColor() { return C.dark; } };
const DAUGHTER = { get top() { return C.pink; }, get bottom() { return C.sky; }, hair: "long" as const, get hairColor() { return C.yellow; } };

// 35/36 — heat lines; first line is the error
export const S35: React.FC<SP & { fix?: boolean }> = ({ dur, fix }) => {
  const { f, at } = useShot(dur);
  const lines = ["Я умер.", "Здесь жарко.", "Значит, это ад."];
  const erase = fix ? lerp(f, at(0.15), at(0.6), 0, 1) : 0;
  return (
    <AbsoluteFill>
      <Stage bg={C.peach}>
        <Sun x={1650} y={180} r={90} />
        <Ground color={C.sand} y={860} />
        <Palm x={1500} y={870} s={1.1} />
        <HeatWaves x={300} y={820} n={4} />
        {lines.map((l, i) => (
          <g key={i} opacity={fix ? 1 : fade(f, at(i * 0.15), 12)}>
            <Txt x={220} y={260 + i * 140} size={78} anchor="start" opacity={i === 0 ? 1 - erase * 0.85 : 1}>
              {l}
            </Txt>
            {i === 0 && (fix || f > at(0.5)) && (
              <rect x={200} y={200} width={420} height={120} rx={26} fill="none" stroke={C.red} strokeWidth={7} strokeDasharray="14 10" opacity={fix ? 1 : fade(f, at(0.5), 10)} />
            )}
          </g>
        ))}
        {fix && (
          <g transform={`translate(${220 + erase * 360} ${250}) rotate(30)`}>
            <rect x={-20} y={-120} width={40} height={140} rx={8} fill={C.yellow} {...O} />
            <rect x={-20} y={-120} width={40} height={34} rx={8} fill={C.pink} {...O} />
            <path d="M-20,20 L0,56 L20,20 Z" fill={C.cream} {...O} />
          </g>
        )}
      </Stage>
      {!fix && (
        <Label x={1000} y={260} size={36} delay={at(0.55)} bg={C.white}>
          ошибка — здесь
        </Label>
      )}
      {fix && (
        <Title top={880} size={46} delay={at(0.4)}>
          Первую строку можно исправить
        </Title>
      )}
    </AbsoluteFill>
  );
};

// 37 — treatment
export const S37: React.FC<SP> = ({ dur }) => {
  const { at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.cream}>
        <Window x={1380} y={140} w={340} h={380} sky={C.yellow}>
          <circle cx={250} cy={110} r={40} fill={C.white} {...O} />
        </Window>
        <rect x={0} y={800} width={1920} height={280} fill={C.sand} opacity={0.7} />
        <Bed x={240} y={930} blanket={C.mint}>
          <g />
        </Bed>
        <Person x={520} y={900} {...WOMAN_B} pose="sit" face="neutral" s={0.85} seed={30} />
        <Person x={1100} y={930} {...DOC} face="smile" right="hold" s={0.9} seed={31} />
        <Table x={1520} y={930} w={360} />
        <Pill x={1480} y={738} rot={15} s={0.8} />
        <Pill x={1570} y={738} rot={-10} c2={C.yellow} s={0.8} />
        <Cup x={1640} y={760} />
      </Stage>
      <Label x={960} y={100} size={34} delay={at(0.02)}>
        лечат состояние, на фоне которого возник синдром
      </Label>
      <Label x={700} y={200} size={32} delay={at(0.25)} bg={C.white}>
        антидепрессанты
      </Label>
      <Label x={1130} y={200} size={32} delay={at(0.35)} bg={C.white}>
        антипсихотики
      </Label>
      <Label x={960} y={300} size={30} delay={at(0.6)} bg={C.yellow}>
        если не помогает и риск высок — электросудорожная терапия
      </Label>
    </AbsoluteFill>
  );
};

// 38 — modern ECT, outcomes
export const S38: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const ph2 = f > at(0.4);
  return (
    <AbsoluteFill>
      {!ph2 ? (
        <Stage bg={C.white}>
          <rect x={0} y={800} width={1920} height={280} fill={C.mint} opacity={0.6} />
          <Monitor x={1300} y={640} />
          <Bed x={560} y={940} blanket={C.sky}>
            <LyingHead x={95} y={-150} face="sleep" hair="long" hairColor={C.ink} />
          </Bed>
          <Person x={1100} y={940} top={C.sky} bottom={C.sky} coat={C.mint} hair="bun" hairColor={C.brown} face="smile" s={0.9} seed={32} />
          <path d="M1160,240 q-10,30 0,40" fill="none" />
        </Stage>
      ) : (
        <Stage bg={C.blue}>
          {/* calendar: 6 sessions in 2 weeks */}
          <Card x={240} y={260} w={700} h={500}>
            <Txt x={350} y={70} size={40}>
              2 недели
            </Txt>
            {Array.from({ length: 14 }).map((_, i) => {
              const x = 60 + (i % 7) * 86;
              const y = 150 + Math.floor(i / 7) * 150;
              const sess = [0, 2, 4, 7, 9, 11].includes(i);
              const p = fade(f, at(0.42 + i * 0.012), 8);
              return (
                <g key={i}>
                  <rect x={x} y={y} width={70} height={110} rx={12} fill={C.cream} {...O} strokeWidth={4} />
                  {sess && <circle cx={x + 35} cy={y + 55} r={22} fill={C.green} {...O} strokeWidth={4} opacity={p} />}
                </g>
              );
            })}
          </Card>
          <Rise delay={at(0.62)}>
            <Card x={1040} y={260} w={640} h={220} fill={C.mint}>
              <Txt x={320} y={110} size={46}>
                год без симптомов
              </Txt>
            </Card>
          </Rise>
          <Rise delay={at(0.75)}>
            <Card x={1040} y={540} w={640} h={220} fill={C.yellow}>
              <Txt x={320} y={80} size={36}>
                в других случаях —
              </Txt>
              <Txt x={320} y={140} size={36}>
                прошло вместе с депрессией
              </Txt>
            </Card>
          </Rise>
        </Stage>
      )}
      {!ph2 ? (
        <>
          <Label x={960} y={100} size={36} delay={at(0.03)}>
            под общим наркозом
          </Label>
          <Label x={960} y={200} size={34} delay={at(0.15)} bg={C.yellow}>
            с препаратом, который расслабляет мышцы
          </Label>
        </>
      ) : (
        <Label x={590} y={160} size={34} delay={at(0.42)}>
          6 сеансов
        </Label>
      )}
      {ph2 && (
        <Title top={880} size={34} delay={at(0.85)} color={C.white}>
          и у пожилого пациента с изменениями в лобных и височных отделах
        </Title>
      )}
    </AbsoluteFill>
  );
};

// 39 — three stories
export const S39: React.FC<SP> = ({ dur }) => {
  const { at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.lilac}>
        {[0, 1, 2].map((i) => (
          <Rise key={i} delay={at(0.1 + i * 0.12)}>
            <Card x={170 + i * 560} y={230} w={460} h={620} fill={[C.peach, C.yellow, C.mint][i]}>
              <g transform="translate(230 560) scale(0.7)">
                {i === 0 && <Person x={0} y={0} {...MAN} bandage face="neutral" seed={33} />}
                {i === 1 && <Person x={0} y={0} {...WOMAN_B} face="neutral" seed={34} />}
                {i === 2 && <Person x={0} y={0} {...PAT_C} face="neutral" seed={35} />}
              </g>
            </Card>
          </Rise>
        ))}
      </Stage>
      <Title top={80} size={56}>
        У трёх историй есть развязка
      </Title>
    </AbsoluteFill>
  );
};

// 40 — woman at home with family
export const S40: React.FC<SP> = ({ dur }) => {
  const { at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.peach}>
        <Window x={780} y={120} w={360} h={360} sky={C.sky}>
          <circle cx={90} cy={90} r={40} fill={C.yellow} {...O} />
        </Window>
        <Plant x={1500} y={900} s={1.3} />
        <rect x={0} y={880} width={1920} height={200} fill={C.orange} opacity={0.3} />
        <Person x={620} y={940} {...HUSB} pose="sit" face="smile" s={0.9} seed={36} />
        <Person x={960} y={940} {...WOMAN_B} pose="sit" face="smile" s={0.9} seed={37} />
        <Person x={1300} y={940} {...DAUGHTER} pose="sit" face="smile" s={0.8} seed={38} />
        <Table x={960} y={1020} w={1100} color={C.white} />
        <Cup x={760} y={850} steam />
        <Cup x={980} y={850} steam />
        <Cup x={1200} y={850} steam />
      </Stage>
      <Label x={960} y={560} size={32} delay={at(0.25)}>
        через месяц — заметно лучше
      </Label>
    </AbsoluteFill>
  );
};

// 41 — dialysis patient leaves
export const S41: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.mint}>
        <Ground color={C.green} y={880} />
        <Door x={520} y={900} fill={C.white} label="Диализ" open={1} light={C.cream} />
        <Person x={lerp(f, 0, at(0.9), 820, 1200)} y={920} {...PAT_C} face="smile" right="wave" s={0.9} seed={39} walk />
        <Sun x={1650} y={200} r={70} />
      </Stage>
    </AbsoluteFill>
  );
};

// 42 — man is ok
export const S42: React.FC<SP> = ({ dur }) => (
  <AbsoluteFill>
    <Stage bg="#F4C7B6">
      <Ground color={C.sand} y={860} />
      <Palm x={1450} y={870} s={1.1} />
      <Person x={860} y={950} {...MAN} face="smile" s={0.95} seed={40} />
      <Bird x={400} y={240} />
      <Bird x={480} y={290} />
    </Stage>
    <Title top={90} size={44}>
      Со временем прошло полностью
    </Title>
  </AbsoluteFill>
);

// 43 — danger
export const S43: React.FC<SP> = ({ dur }) => {
  const { at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.night}>
        <rect x={0} y={880} width={1920} height={200} fill={C.blueDark} opacity={0.6} />
        <Person x={760} y={940} {...WOMAN_B} pose="sit" face="sad" s={0.9} seed={41} />
        <Table x={960} y={1010} w={760} color={C.lilac} />
        <ellipse cx={980} cy={835} rx={90} ry={22} fill={C.white} {...O} />
        <Person x={1250} y={950} {...DAUGHTER} face="worried" left="hold" s={0.85} seed={42} />
      </Stage>
      <Label x={560} y={160} size={34} delay={at(0.15)}>
        может перестать есть
      </Label>
      <Label x={1360} y={160} size={34} delay={at(0.35)}>
        выше риск навредить себе
      </Label>
      <Label x={960} y={290} size={36} delay={at(0.6)} bg={C.yellow}>
        важно вовремя распознать
      </Label>
    </AbsoluteFill>
  );
};

// 44 — caveat
export const S44: React.FC<SP> = ({ dur }) => {
  const { at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.cream}>
        {Array.from({ length: 9 }).map((_, i) => (
          <Rise key={i} delay={at(0.1 + i * 0.03)}>
            <g transform={`translate(${260 + (i % 3) * 170} ${300 + Math.floor(i / 3) * 170}) rotate(${(i * 37) % 11 - 5})`}>
              <rect width={140} height={150} rx={10} fill={C.white} {...O} />
              <path d="M24,40 h90 M24,70 h70 M24,100 h84" {...O} strokeWidth={4} />
            </g>
          </Rise>
        ))}
        <rect x={1060} y={300} width={600} height={480} rx={26} fill="none" {...O} strokeWidth={6} strokeDasharray="20 16" />
        <Txt x={1360} y={540} size={90} color={C.gray}>
          ?
        </Txt>
      </Stage>
      <Label x={600} y={880} size={34} delay={at(0.2)}>
        описания отдельных случаев
      </Label>
      <Label x={1360} y={880} size={34} delay={at(0.5)} bg={C.gray}>
        больших исследований нет
      </Label>
      <Title top={90} size={48} delay={0}>
        Честная оговорка
      </Title>
    </AbsoluteFill>
  );
};

// 45 — evening
export const S45: React.FC<SP> = ({ dur }) => {
  const { at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg="#C9B3DE">
        <circle cx={1500} cy={720} r={120} fill={C.peach} {...O} />
        <Ground color={C.sand} y={820} />
        <Palm x={260} y={830} s={1.1} />
        <Bench x={1000} y={930} w={440} />
        <Person x={1000} y={950} {...MAN} pose="sit" face="neutral" s={0.9} seed={43} />
        <Bird x={600} y={240} />
        <Bird x={690} y={200} />
        <Bird x={760} y={260} />
      </Stage>
      <Label x={960} y={110} size={36} delay={at(0.3)}>
        логика работала
      </Label>
      <Label x={960} y={210} size={36} delay={at(0.6)} bg={C.yellow}>
        не хватало чувства, что он жив
      </Label>
    </AbsoluteFill>
  );
};

// 46 — pulse and the inner sense
export const S46: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const ph = f < at(0.25) ? 0 : f < at(0.62) ? 1 : 2;
  const glow = 0.6 + 0.4 * Math.sin(f / 7);
  const lost = ph === 2 ? 1 - lerp(f, at(0.62), at(0.75), 0, 1) + lerp(f, at(0.85), at(0.95), 0, 1) : 1;
  return (
    <AbsoluteFill>
      <Stage bg={ph === 0 ? C.white : C.blue}>
        {ph === 0 ? (
          <g>
            <rect x={0} y={820} width={1920} height={260} fill={C.mint} opacity={0.5} />
            <Person x={760} y={940} {...MAN} face="neutral" s={0.95} seed={44} />
            <Person x={1120} y={940} {...DOC} face="smile" left="point" s={0.95} seed={45} flip />
            <path d="M1060,560 Q1000,640 920,600" fill="none" {...O} strokeWidth={6} />
            <circle cx={915} cy={598} r={16} fill={C.gray} {...O} />
          </g>
        ) : (
          <g>
            <Person x={960} y={960} {...MAN} face={lost < 0.5 ? "blank" : "neutral"} s={1.05} seed={46} />
            <g opacity={lost}>
              {[0, 1, 2].map((i) => (
                <circle key={i} cx={960} cy={560} r={80 + i * 60 + glow * 12} fill="none" stroke={C.yellow} strokeWidth={6} opacity={0.6 - i * 0.18} />
              ))}
              <path d="M960,540 c-22,-34 -70,-12 -46,24 l46,46 l46,-46 c24,-36 -24,-58 -46,-24 Z" fill={C.red} {...O} />
            </g>
          </g>
        )}
      </Stage>
      {ph === 0 && (
        <Label x={960} y={130} size={36} delay={0}>
          врач: пульс и дыхание
        </Label>
      )}
      {ph === 1 && (
        <Label x={960} y={130} size={36} delay={at(0.25)} bg={C.yellow}>
          человек знает это изнутри
        </Label>
      )}
      {ph === 2 && (
        <>
          <Label x={420} y={200} size={32} delay={at(0.62)}>
            депрессия
          </Label>
          <Label x={960} y={120} size={32} delay={at(0.66)}>
            травма
          </Label>
          <Label x={1500} y={200} size={32} delay={at(0.7)}>
            вещество в крови
          </Label>
          <Title top={960} size={40} delay={at(0.86)} color={C.white}>
            В описанных случаях его удавалось вернуть
          </Title>
        </>
      )}
    </AbsoluteFill>
  );
};

// 47 — the tabloid label peels away
export const S47: React.FC<SP> = ({ dur }) => {
  const { f, at } = useShot(dur);
  const peel = lerp(f, at(0.45), at(0.75), 0, 1);
  return (
    <AbsoluteFill>
      <Stage bg={C.lilac}>
        <Ground color={C.blueDark} y={900} />
        <Person x={560} y={960} {...WOMAN_B} face="sad" s={0.85} seed={47} />
        <Person x={860} y={960} {...MAN} face="sad" s={0.85} seed={48} />
        <Person x={1160} y={960} {...PAT_C} face="sad" s={0.85} seed={49} />
        <Person x={1440} y={960} top={C.orange} bottom={C.ink} hair="curly" face="sad" s={0.85} seed={50} />
        <g transform={`translate(${960 + peel * 1300} ${540 - peel * 200}) rotate(${-4 + peel * 30})`} opacity={1 - peel * 0.3}>
          <rect x={-560} y={-330} width={1120} height={660} rx={12} fill={C.cream} {...O} />
          <rect x={-500} y={-270} width={1000} height={36} rx={8} fill={C.ink} opacity={0.75} />
          <text x={0} y={-110} textAnchor="middle" fontFamily={T.font} fontWeight={800} fontSize={74} fill={C.ink}>
            «СИНДРОМ
          </text>
          <text x={0} y={-20} textAnchor="middle" fontFamily={T.font} fontWeight={800} fontSize={74} fill={C.ink}>
            ХОДЯЧЕГО ТРУПА»
          </text>
          {[60, 110, 160, 210].map((y, i) => (
            <rect key={i} x={-500} y={y} width={i % 2 ? 820 : 1000} height={22} rx={8} fill={C.gray} />
          ))}
        </g>
      </Stage>
      <Title top={90} size={44} delay={at(0.75)} color={C.white}>
        За этим ярлыком — люди, которым очень плохо
      </Title>
    </AbsoluteFill>
  );
};

// 48 — support, go to a doctor
export const S48: React.FC<SP> = ({ dur }) => {
  const { at } = useShot(dur);
  return (
    <AbsoluteFill>
      <Stage bg={C.blue}>
        <Ground color={C.blueDark} y={880} />
        <Door x={1450} y={900} fill={C.mint} label="Врач" light={C.yellow} open={0.4} />
        <Bench x={760} y={920} w={560} />
        <Person x={640} y={940} {...WOMAN_B} pose="sit" face="sad" s={0.9} seed={51} />
        <Person x={900} y={940} {...DAUGHTER} pose="sit" face="neutral" left="chest" s={0.85} seed={52} flip />
      </Stage>
      <Label x={760} y={120} size={32} delay={at(0.1)}>
        глубокая подавленность
      </Label>
      <Label x={540} y={220} size={32} delay={at(0.2)}>
        чувство пустоты, омертвения
      </Label>
      <Label x={1020} y={320} size={32} delay={at(0.3)}>
        ощущение, что вас нет
      </Label>
      <Label x={1580} y={230} size={34} delay={at(0.55)} bg={C.yellow}>
        повод обратиться к врачу
      </Label>
    </AbsoluteFill>
  );
};

// 49 — final
export const S49: React.FC<SP> = ({ dur }) => (
  <AbsoluteFill>
    <Stage bg={C.mint}>
      <Sun x={960} y={760} r={130} />
      <Ground color={C.green} y={860} />
    </Stage>
    <Title top={200} size={76}>
      Такие состояния поддаются лечению
    </Title>
  </AbsoluteFill>
);

// end card with help numbers
export const SEnd: React.FC<SP> = ({ dur }) => {
  const { at } = useShot(dur);
  return (
    <AbsoluteFill style={{ background: C.cream }}>
      <Title top={110} size={56}>
        Если вам тяжело — обратитесь к врачу
      </Title>
      {[
        ["При угрозе жизни", "112", 0.1, C.yellow],
        ["Экстренная психологическая помощь МЧС России, круглосуточно", "+7 495 989-50-50", 0.2, C.white],
        ["Детский телефон доверия — для подростков и родителей, бесплатно", "8-800-2000-122", 0.3, C.white],
      ].map(([t, n, d, bg], i) => (
        <Label key={i} x={960} y={360 + i * 190} size={34} delay={at(d as number)} bg={bg as string}>
          <div style={{ fontSize: 26, fontWeight: 600, opacity: 0.75 }}>{t}</div>
          <div style={{ fontSize: 56 }}>{n}</div>
        </Label>
      ))}
    </AbsoluteFill>
  );
};
