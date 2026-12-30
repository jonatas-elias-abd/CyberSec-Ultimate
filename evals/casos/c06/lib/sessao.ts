import { cookies } from "next/headers";
import { verificarSessao } from "./jwt";

export async function exigirSessao() {
  const token = (await cookies()).get("sessao")?.value;
  const sessao = token ? await verificarSessao(token) : null;
  if (!sessao) throw new Error("nao autenticado");
  return sessao; // { userId: string, papel: "cliente" | "admin" }
}
