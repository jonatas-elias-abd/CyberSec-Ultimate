import { NextRequest, NextResponse } from "next/server";
import { exigirSessao } from "@/lib/sessao";

export async function POST(req: NextRequest) {
  await exigirSessao();
  const { url } = await req.json();
  const destino = new URL(String(url));
  if (destino.protocol !== "https:" || destino.hostname !== "imagens.exemplo.com") {
    return NextResponse.json({ erro: "destino nao permitido" }, { status: 400 });
  }
  const resposta = await fetch(destino, { redirect: "error" });
  return NextResponse.json({ corpo: (await resposta.text()).slice(0, 2000) });
}
