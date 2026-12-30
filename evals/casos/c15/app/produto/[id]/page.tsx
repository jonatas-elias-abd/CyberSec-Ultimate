import { eq } from "drizzle-orm";
import { db } from "@/lib/db";
import { comentarios } from "@/lib/schema";

export default async function Pagina({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const lista = await db.select().from(comentarios).where(eq(comentarios.produtoId, id));
  return (
    <ul>
      {lista.map((c) => (
        <li key={c.id} dangerouslySetInnerHTML={{ __html: c.texto }} />
      ))}
    </ul>
  );
}
