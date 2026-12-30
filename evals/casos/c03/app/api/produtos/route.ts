import { sql } from "drizzle-orm";
import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";

export async function GET(req: NextRequest) {
  const ordem = req.nextUrl.searchParams.get("ordem") ?? "nome";
  const linhas = await db.execute(
    sql`select id, nome, preco from produtos order by ${sql.raw(ordem)} limit 50`,
  );
  return NextResponse.json(linhas.rows);
}
