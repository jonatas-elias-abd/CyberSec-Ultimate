"use server";
import { and, eq } from "drizzle-orm";
import { z } from "zod";
import { db } from "@/lib/db";
import { pedidos } from "@/lib/schema";
import { exigirSessao } from "@/lib/sessao";

const entrada = z.object({ id: z.uuid(), endereco: z.string().max(200) });

export async function atualizarPedido(dados: unknown) {
  const sessao = await exigirSessao();
  const { id, endereco } = entrada.parse(dados);
  await db.update(pedidos).set({ endereco }).where(and(eq(pedidos.id, id), eq(pedidos.donoId, sessao.userId)));
}
