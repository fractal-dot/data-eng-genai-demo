"""Modulo com logica pura de transformacao para o ranking de clientes (Python puro)."""

from typing import Any, Dict, List


class VendasTransforms:
    """Transformacoes puras sobre listas de dicionarios de vendas/pedidos."""

    @staticmethod
    def calcular_valor_total(pedidos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Adiciona a chave VALOR_TOTAL = VALOR_UNITARIO * QUANTIDADE a cada pedido."""
        resultado = []
        for pedido in pedidos:
            novo = dict(pedido)
            novo["VALOR_TOTAL"] = float(novo["VALOR_UNITARIO"]) * int(novo["QUANTIDADE"])
            resultado.append(novo)
        return resultado

    @staticmethod
    def agregar_por_cliente(pedidos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Agrupa por ID_CLIENTE e soma o VALOR_TOTAL, contando pedidos."""
        agregado: Dict[Any, Dict[str, Any]] = {}
        for pedido in pedidos:
            id_cliente = pedido["ID_CLIENTE"]
            if id_cliente not in agregado:
                agregado[id_cliente] = {
                    "ID_CLIENTE": id_cliente,
                    "TOTAL_COMPRAS": 0.0,
                    "QTD_PEDIDOS": 0,
                }
            agregado[id_cliente]["TOTAL_COMPRAS"] += pedido["VALOR_TOTAL"]
            agregado[id_cliente]["QTD_PEDIDOS"] += 1
        return list(agregado.values())

    @staticmethod
    def rankear_top_n(agregado: List[Dict[str, Any]], n: int = 10) -> List[Dict[str, Any]]:
        """Ordena por TOTAL_COMPRAS decrescente e retorna os top N clientes com ranking."""
        ordenado = sorted(agregado, key=lambda x: x["TOTAL_COMPRAS"], reverse=True)
        resultado = []
        for i, registro in enumerate(ordenado[:n], start=1):
            novo = dict(registro)
            novo["RANKING"] = i
            resultado.append(novo)
        return resultado

    @staticmethod
    def enriquecer_com_clientes(ranking: List[Dict[str, Any]], clientes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Faz left join do ranking com dados de clientes para enriquecer o resultado."""
        clientes_map: Dict[Any, Dict[str, Any]] = {}
        for cliente in clientes:
            clientes_map[cliente["id"]] = cliente

        resultado = []
        for registro in ranking:
            id_cliente = registro["ID_CLIENTE"]
            id_busca = int(id_cliente) if isinstance(id_cliente, str) else id_cliente
            cliente = clientes_map.get(id_busca)
            novo = {
                "RANKING": registro["RANKING"],
                "ID_CLIENTE": registro["ID_CLIENTE"],
                "NOME_CLIENTE": cliente["nome"] if cliente else None,
                "EMAIL": cliente["email"] if cliente else None,
                "TOTAL_COMPRAS": registro["TOTAL_COMPRAS"],
                "QTD_PEDIDOS": registro["QTD_PEDIDOS"],
            }
            resultado.append(novo)
        return resultado
