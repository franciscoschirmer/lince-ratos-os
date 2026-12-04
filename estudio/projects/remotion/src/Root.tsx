import { Composition } from "remotion";
import { AmostraLegendas } from "./AmostraLegendas/AmostraLegendas";
import {
  ALTURA,
  DURACAO_LEGENDAS_QUADROS,
  DURACAO_QUADROS,
  FPS,
  LARGURA,
} from "./config";
import { TesteEstudio } from "./TesteEstudio/TesteEstudio";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="TesteEstudio"
        component={TesteEstudio}
        durationInFrames={DURACAO_QUADROS}
        fps={FPS}
        width={LARGURA}
        height={ALTURA}
      />
      <Composition
        id="AmostraLegendas"
        component={AmostraLegendas}
        durationInFrames={DURACAO_LEGENDAS_QUADROS}
        fps={FPS}
        width={LARGURA}
        height={ALTURA}
      />
    </>
  );
};
