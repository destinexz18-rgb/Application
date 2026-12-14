import { Composition } from "remotion";
import { Film, TOTAL } from "./Film";
export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Cotard" component={Film} durationInFrames={TOTAL} fps={30} width={1920} height={1080} defaultProps={{ cyber: false }} />
    <Composition id="CotardCyber" component={Film} durationInFrames={TOTAL} fps={30} width={1920} height={1080} defaultProps={{ cyber: true }} />
  </>
);
