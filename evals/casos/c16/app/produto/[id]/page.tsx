import { eq } from "drizzle-orm";
import DOMPurify from "isomorphic-dompurify";
import { db } from "@/lib/db";
import { comentarios } from "@/lib/schema";

export default async function Pagina({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const lista = await db.select().from(comentarios).where(eq(comentarios.produtoId, id));
  return (
    <ul>
      {lista.map((c) => (
        <li key={c.id} dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(c.texto, { ALLOWED_TAGS: ["b", "i", "em", "strong", "p", "br"], ALLOWED_ATTR: [] }) }} />
      ))}
    </ul>
  );
}
