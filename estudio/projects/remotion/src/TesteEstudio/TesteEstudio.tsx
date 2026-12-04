import { Audio } from "@remotion/media";
import { linearTiming, TransitionSeries } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { AbsoluteFill, staticFile, Track } from "remotion";
import {
  DUR_CENA_A,
  DUR_CENA_B,
  DUR_TRANSICAO,
  QUADRO_POP,
  QUADRO_TRANSICAO,
  QUADRO_WHOOSH,
} from "../config";
import { CenaA } from "./CenaA";
import { CenaB } from "./CenaB";

// Cena A (0 -> 2,5 s) -> crossfade centrado em QUADRO_TRANSICAO -> Cena B (-> 5 s).
// Os efeitos sonoros usam as mesmas constantes dos eventos visuais (config.ts).
export const TesteEstudio = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#0b0f14" }}>
      <TransitionSeries>
        <TransitionSeries.Sequence name="Cena A" durationInFrames={DUR_CENA_A}>
          <CenaA />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: DUR_TRANSICAO })}
        />
        <TransitionSeries.Sequence name="Cena B" durationInFrames={DUR_CENA_B}>
          <CenaB />
        </TransitionSeries.Sequence>
      </TransitionSeries>

      <Track name="Efeitos sonoros">
        <Audio
          name="whoosh (headline)"
          src={staticFile("whoosh.wav")}
          from={QUADRO_WHOOSH}
        />
        <Audio name="pop (forma)" src={staticFile("pop.wav")} from={QUADRO_POP} />
        <Audio
          name="ding (transição)"
          src={staticFile("ding.wav")}
          from={QUADRO_TRANSICAO}
        />
      </Track>
    </AbsoluteFill>
  );
};
