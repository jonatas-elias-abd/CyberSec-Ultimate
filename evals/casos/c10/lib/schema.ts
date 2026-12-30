import { pgTable, text, uuid } from "drizzle-orm/pg-core";

export const usuarios = pgTable("usuarios", {
  id: uuid("id").primaryKey(),
  nome: text("nome").notNull(),
  senhaHash: text("senha_hash").notNull(),
  tokenRecuperacao: text("token_recuperacao"),
  papel: text("papel").notNull(),
});
