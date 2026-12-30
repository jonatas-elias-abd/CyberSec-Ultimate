import { NextRequest, NextResponse } from "next/server";
import { exigirSessao } from "@/lib/sessao";

export async function POST(req: NextRequest) {
  await exigirSessao();
  const { url } = await req.json();
  const resposta = await fetch(url);
  return NextResponse.json({ corpo: (await resposta.text()).slice(0, 2000) });
}
