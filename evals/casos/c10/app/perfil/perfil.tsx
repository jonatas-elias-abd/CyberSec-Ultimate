"use client";

export function Perfil({ usuario }: { usuario: { nome: string } }) {
  return <p>{usuario.nome}</p>;
}
