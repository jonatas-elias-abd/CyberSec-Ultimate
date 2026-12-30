import { eq } from "drizzle-orm";
import { db } from "@/lib/db";
import { usuarios } from "@/lib/schema";
import { exigirSessao } from "@/lib/sessao";
import { Perfil } from "./perfil";

export default async function Pagina() {
  const sessao = await exigirSessao();
  const [usuario] = await db.select({ nome: usuarios.nome }).from(usuarios).where(eq(usuarios.id, sessao.userId));
  return <Perfil usuario={usuario} />;
}
