import {
  AbsoluteFill,
  Easing,
  Img,
  Interactive,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { QUADRO_POP } from "../config";
import { fontFamily } from "../fontes";

// Headline: entra com mola (translateY + opacity) a partir do quadro 0 da cena.
// O whoosh toca em QUADRO_WHOOSH (= 0), o mesmo quadro em que esta mola começa.
const Headline = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <Interactive.Div
      name="Headline"
      style={{
        position: "absolute",
        left: 80,
        right: 80,
        top: 560,
        fontFamily,
        fontSize: 112,
        fontWeight: 700,
        lineHeight: 1.05,
        letterSpacing: -2,
        color: "#f5f1e8",
        textAlign: "center",
        translate: interpolate(frame, [0, 1 * fps], ["0px 160px", "0px 0px"], {
          easing: Easing.spring({ damping: 200 }),
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        }),
        opacity: interpolate(frame, [0, 1 * fps], [0, 1], {
          easing: Easing.spring({ damping: 200 }),
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        }),
      }}
    >
      Estúdio de Motion pronto
    </Interactive.Div>
  );
};

const Subtitulo = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <Interactive.Div
      name="Subtítulo"
      style={{
        position: "absolute",
        left: 80,
        right: 80,
        top: 940,
        fontFamily,
        fontSize: 44,
        fontWeight: 400,
        color: "#9fb3c8",
        textAlign: "center",
        opacity: interpolate(frame, [1 * fps, 2 * fps], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        }),
      }}
    >
      Remotion 4 · 1080×1920 · 30 fps
    </Interactive.Div>
  );
};

// Forma animada: anel que cresce com mola e gira, com um ponto orbitando.
// Vive dentro de um <Sequence from={QUADRO_POP}>, então o quadro 0 daqui é o
// mesmo quadro em que o pop.wav toca.
const Forma = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <Interactive.Div
      name="Anel orbital"
      style={{
        position: "absolute",
        left: 390,
        top: 1140,
        width: 300,
        height: 300,
        borderRadius: 150,
        border: "16px solid #ff7a1a",
        boxSizing: "border-box",
        scale: interpolate(frame, [0, 1 * fps], [0, 1], {
          easing: Easing.spring({ damping: 12 }),
          output: "perceptual-scale",
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        }),
        rotate: interpolate(frame, [0, 2 * fps], ["0deg", "360deg"], {
          extrapolateLeft: "clamp",
          extrapolateRight: "extend",
        }),
      }}
    >
      <div
        style={{
          position: "absolute",
          left: 110,
          top: -34,
          width: 48,
          height: 48,
          borderRadius: 24,
          backgroundColor: "#f5f1e8",
        }}
      />
    </Interactive.Div>
  );
};

export const CenaA = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#0b0f14" }}>
      <Interactive.Div
        name="Etiqueta da cena"
        style={{
          position: "absolute",
          left: 80,
          bottom: 100,
          fontFamily,
          fontSize: 44,
          fontWeight: 400,
          letterSpacing: 2,
          textTransform: "uppercase",
          color: "#5c6f82",
        }}
      >
        Teste do estúdio
      </Interactive.Div>
      <Headline />
      <Subtitulo />
      <Sequence name="Forma (pop)" from={QUADRO_POP} layout="none">
        <Forma />
      </Sequence>
      <Img
        name="Quadro de teste"
        src={staticFile("quadro-teste.png")}
        style={{
          position: "absolute",
          right: 80,
          top: 100,
          width: 160,
          height: 160,
          borderRadius: 20,
          opacity: 0.9,
        }}
      />
    </AbsoluteFill>
  );
};
