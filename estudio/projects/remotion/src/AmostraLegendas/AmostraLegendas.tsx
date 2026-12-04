import { AbsoluteFill, OffthreadVideo, staticFile, useVideoConfig } from "remotion";
import { legendasAmostraFalaPt } from "./legendas-amostra-fala-pt";
import { WordHighlightCaptions } from "./word-highlight-captions.element";

// Vídeo 720x1280 esticado pra cobrir 1080x1920 (escala 1,5) com o áudio original,
// e legendas com destaque palavra a palavra no terço inferior, dentro da área segura.
// As legendas vêm de dados externos (transcrição convertida por
// scripts/converter-legendas.mjs), então o editor de legendas do Studio não grava
// de volta nelas: pra mudar, edite o JSON e rode o script de novo.
export const AmostraLegendas = () => {
  const { fps } = useVideoConfig();

  return (
    <>
      <AbsoluteFill style={{ backgroundColor: "#000000" }}>
        <OffthreadVideo
          name="Amostra de fala (pt)"
          src={staticFile("amostra-fala-pt.mp4")}
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
      </AbsoluteFill>
      <WordHighlightCaptions
        name="Legendas (palavra a palavra)"
        captions={legendasAmostraFalaPt}
        combineTokensWithinMilliseconds={1200}
        width={900}
        from={0}
        durationInFrames={16 * fps}
        style={{ position: "absolute", bottom: 300, translate: "90px 0px" }}
      />
    </>
  );
};
