import {
  AbsoluteFill,
  Interactive,
  interpolate,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { fontFamily } from "../fontes";

const Encerramento = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <Interactive.Div
      name="Texto de encerramento"
      style={{
        position: "absolute",
        left: 80,
        right: 80,
        bottom: 220,
        fontFamily,
        fontSize: 84,
        fontWeight: 700,
        lineHeight: 1.1,
        color: "#f5f1e8",
        textAlign: "center",
        textShadow: "0px 4px 24px rgba(0,0,0,0.6)",
        opacity: interpolate(frame, [1 * fps, 2 * fps], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        }),
        translate: interpolate(frame, [1 * fps, 2 * fps], ["0px 40px", "0px 0px"], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        }),
      }}
    >
      Pronto para produzir
    </Interactive.Div>
  );
};

export const CenaB = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#000000" }}>
      <OffthreadVideo
        name="Mídia de teste"
        src={staticFile("midia-teste.mp4")}
        muted
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />
      <Interactive.Div
        name="Rótulo da mídia"
        style={{
          position: "absolute",
          left: 80,
          top: 100,
          padding: "16px 28px",
          borderRadius: 16,
          backgroundColor: "rgba(11, 15, 20, 0.78)",
          fontFamily,
          fontSize: 44,
          fontWeight: 400,
          color: "#f5f1e8",
        }}
      >
        mídia de teste local
      </Interactive.Div>
      <Encerramento />
    </AbsoluteFill>
  );
};
