"use server";
import { z } from "zod";
import { db } from "@/lib/db";
import { comentarios } from "@/lib/schema";
import { exigirSessao } from "@/lib/sessao";

const entrada = z.object({ produtoId: z.uuid(), texto: z.string().max(2000) });

export async function comentar(dados: unknown) {
  const sessao = await exigirSessao();
  await db.insert(comentarios).values({ ...entrada.parse(dados), autorId: sessao.userId });
}
