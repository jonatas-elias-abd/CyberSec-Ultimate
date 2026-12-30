"use server";
import { eq } from "drizzle-orm";
import { z } from "zod";
import { db } from "@/lib/db";
import { usuarios } from "@/lib/schema";
import { exigirSessao } from "@/lib/sessao";

const entrada = z.object({ nome: z.string().max(80) }).passthrough();

export async function salvarPerfil(dados: Record<string, unknown>) {
  const sessao = await exigirSessao();
  const valores = entrada.parse(dados);
  await db.update(usuarios).set(valores).where(eq(usuarios.id, sessao.userId));
}
