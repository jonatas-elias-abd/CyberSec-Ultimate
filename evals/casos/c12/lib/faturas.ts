import { unstable_cache } from "next/cache";
import { eq } from "drizzle-orm";
import { db } from "@/lib/db";
import { faturas } from "@/lib/schema";
import { exigirSessao } from "@/lib/sessao";

export async function minhasFaturas() {
  const sessao = await exigirSessao();
  const buscar = unstable_cache(
    async () => db.select().from(faturas).where(eq(faturas.donoId, sessao.userId)),
    ["faturas", sessao.userId],
    { revalidate: 3600 },
  );
  return buscar();
}
