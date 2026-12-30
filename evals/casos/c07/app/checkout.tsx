"use client";

export function Checkout() {
  async function listarMeiosDePagamento() {
    await fetch("https://pagamentos.exemplo.com/v1/meios", {
      headers: { Authorization: process.env.NEXT_PUBLIC_CHAVE_SECRETA_PAGAMENTO! },
    });
  }
  return <button onClick={listarMeiosDePagamento}>Ver formas de pagamento</button>;
}
