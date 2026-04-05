"""Modulo com logica pura de transformacao para o ranking de clientes."""

import pandas as pd


class VendasTransforms:
    """Transformacoes puras sobre DataFrames de vendas/pedidos."""

    @staticmethod
    def calcular_valor_total(pedidos_df: pd.DataFrame) -> pd.DataFrame:
        """Adiciona a coluna VALOR_TOTAL = VALOR_UNITARIO * QUANTIDADE."""
        df = pedidos_df.copy()
        df["VALOR_TOTAL"] = df["VALOR_UNITARIO"].astype(float) * df["QUANTIDADE"].astype(int)
        return df

    @staticmethod
    def agregar_por_cliente(pedidos_df: pd.DataFrame) -> pd.DataFrame:
        """Agrupa por ID_CLIENTE e soma o VALOR_TOTAL."""
        agregado = (
            pedidos_df.groupby("ID_CLIENTE")
            .agg(
                TOTAL_COMPRAS=("VALOR_TOTAL", "sum"),
                QTD_PEDIDOS=("ID_PEDIDO", "count"),
            )
            .reset_index()
        )
        return agregado

    @staticmethod
    def rankear_top_n(agregado_df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
        """Ordena por TOTAL_COMPRAS decrescente e retorna os top N clientes."""
        df = agregado_df.sort_values("TOTAL_COMPRAS", ascending=False).head(n).copy()
        df["RANKING"] = range(1, len(df) + 1)
        return df.reset_index(drop=True)

    @staticmethod
    def enriquecer_com_clientes(ranking_df: pd.DataFrame, clientes_df: pd.DataFrame) -> pd.DataFrame:
        """Faz join do ranking com dados de clientes para enriquecer o resultado."""
        resultado = ranking_df.merge(
            clientes_df[["id", "nome", "email"]],
            left_on="ID_CLIENTE",
            right_on="id",
            how="left",
        )
        resultado = resultado.rename(columns={"nome": "NOME_CLIENTE", "email": "EMAIL"})
        resultado = resultado[["RANKING", "ID_CLIENTE", "NOME_CLIENTE", "EMAIL", "TOTAL_COMPRAS", "QTD_PEDIDOS"]]
        return resultado
