"""
Agente CSV de Vendas integrado ao Microsoft Agent Framework.
Responde perguntas do domínio de vendas a partir de data/vendas.csv, em modo estrito.
"""
import csv
import os
from typing import List, Dict, Optional

class VendasAgent:
    """
    Lê o CSV de vendas e responde perguntas do domínio.
    Retorna None quando a pergunta não for do domínio de vendas.
    """

    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.vendas = self._carregar_csv()
        print(f"VendasAgent inicializado com {len(self.vendas)} registros")

    def _carregar_csv(self) -> List[Dict[str, str]]:
        if not os.path.exists(self.csv_path):
            raise FileNotFoundError(f"Arquivo CSV não encontrado em {self.csv_path}")
        with open(self.csv_path, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = [linha for linha in reader]
            if not rows:
                print("⚠️ Aviso: vendas.csv está vazio.")
            return rows

    def list_columns(self) -> List[str]:
        """Retorna os cabeçalhos disponíveis"""
        if not self.vendas:
            return []
        return list(self.vendas[0].keys())

    def is_sales_query(self, texto: str) -> bool:
        """Classificador simples de intenções do domínio de vendas"""
        palavras_chave = [
            "venda", "vendas", "produto", "cliente", "categoria",
            "quantidade", "preço", "preco", "total", "região", "regiao",
            "lucro", "faturamento", "csv", "nota", "pedido", "tabela"
        ]
        t = (texto or "").lower()
        return any(p in t for p in palavras_chave)

    def _get(self, row: Dict[str, str], *keys: str, default=None):
        for k in keys:
            if k in row and row[k] not in (None, ""):
                return row[k]
        return default

    async def process(self, user_input: str) -> Optional[str]:
        """
        Executa a resposta com base no CSV quando a pergunta é de vendas.
        Retorna None quando NÃO for de vendas (para fallback no LLM).
        """
        if not self.is_sales_query(user_input):
            return None  # não é domínio de vendas → deixa outro agente responder

        q = (user_input or "").lower().strip()

        # Rotas suportadas
        try:
            if "mais vendido" in q or "mais vendidos" in q:
                return self._produto_mais_vendido()
            if "total" in q and ("venda" in q or "vendas" in q):
                return self._total_vendas()
            if "cliente" in q and ("quant" in q or "número" in q or "numero" in q):
                return self._total_clientes()
            if "categoria" in q and "total" in q:
                return self._total_por_categoria()

            # Se é vendas mas não está entre as intents suportadas
            return "Pergunta sobre vendas detectada. Use: 'produto mais vendido', 'total de vendas', 'número de clientes' ou 'total por categoria'."

        except Exception as e:
            return f"Erro ao processar os dados de vendas: {e}"

    def _produto_mais_vendido(self) -> str:
        contador: Dict[str, int] = {}
        for v in self.vendas:
            produto = self._get(v, "Produto", "produto", default="DESCONHECIDO")
            qtd = self._get(v, "Quantidade", "quantidade", default="0")
            try:
                qtd_num = int(float(str(qtd).replace(",", ".")))
            except:
                qtd_num = 0
            contador[produto] = contador.get(produto, 0) + qtd_num
        if not contador:
            return "Não há dados suficientes para calcular o produto mais vendido."
        produto_top = max(contador, key=contador.get)
        return f"📊 O produto mais vendido foi **{produto_top}**, com {contador[produto_top]} unidades."

    def _total_vendas(self) -> str:
        total = 0.0
        for v in self.vendas:
            val = self._get(v, "Total", "total", "Valor", "valor", default="0")
            try:
                total += float(str(val).replace(",", "."))
            except:
                continue
        return f"💰 O total de vendas registradas é de **R$ {total:,.2f}**."

    def _total_clientes(self) -> str:
        clientes = set(
            (self._get(v, "Cliente", "cliente", default="")).strip()
            for v in self.vendas if self._get(v, "Cliente", "cliente", default=None)
        )
        return f"👥 O sistema possui **{len(clientes)} clientes únicos** no histórico de vendas."

    def _total_por_categoria(self) -> str:
        por_cat: Dict[str, float] = {}
        for v in self.vendas:
            cat = (self._get(v, "Categoria", "categoria", default="DESCONHECIDA") or "DESCONHECIDA").strip()
            val = self._get(v, "Total", "total", "Valor", "valor", default="0")
            try:
                num = float(str(val).replace(",", "."))
            except:
                num = 0.0
            por_cat[cat] = por_cat.get(cat, 0.0) + num
        if not por_cat:
            return "Não há dados suficientes para calcular total por categoria."
        linhas = [f"- **{k}**: R$ {v:,.2f}" for k, v in sorted(por_cat.items(), key=lambda x: x[0])]
        return "📈 **Total de vendas por categoria:**\n" + "\n".join(linhas)