"use client";

export function Checkout() {
  async function listarMeiosDePagamento() {
    await fetch("https://pagamentos.exemplo.com/v1/meios", {
      headers: { "X-Chave-Publicavel": process.env.NEXT_PUBLIC_CHAVE_PUBLICAVEL! },
    });
  }
  return <button onClick={listarMeiosDePagamento}>Ver formas de pagamento</button>;
}
