"""Modulo responsavel pela leitura e escrita de dados via catalogo (Python puro)."""

import csv
import json
import logging
import os
from typing import Any, Dict, List

from src.core.exceptions import DataIOError


class DataIOManager:
    """Gerencia operacoes de leitura e escrita de dados utilizando o catalogo de configuracao."""

    def __init__(self, catalogo: Dict[str, Dict[str, Any]], base_path: str) -> None:
        self._catalogo = catalogo
        self._base_path = base_path
        self._logger = logging.getLogger("top10_pipeline.DataIOManager")

    def _resolver_caminho(self, caminho_relativo: str) -> str:
        """Resolve o caminho fisico a partir do caminho relativo no catalogo."""
        return os.path.join(self._base_path, caminho_relativo)

    def _ler_json(self, caminho: str) -> List[Dict[str, Any]]:
        """Le um arquivo JSON lines (um objeto JSON por linha)."""
        registros: List[Dict[str, Any]] = []
        try:
            with open(caminho, "r", encoding="utf-8") as f:
                for linha in f:
                    linha = linha.strip()
                    if linha:
                        registros.append(json.loads(linha))
        except json.JSONDecodeError as e:
            raise DataIOError(f"Erro ao parsear JSON em '{caminho}': {e}")
        except FileNotFoundError:
            raise DataIOError(f"Arquivo nao encontrado: {caminho}")
        return registros

    def _ler_csv(self, caminho: str, opcoes: Dict[str, str]) -> List[Dict[str, Any]]:
        """Le arquivo(s) CSV de um caminho (arquivo ou diretorio)."""
        separador = opcoes.get("sep", ",")
        tem_header = opcoes.get("header", "true").lower() == "true"
        registros: List[Dict[str, Any]] = []

        if os.path.isdir(caminho):
            arquivos = sorted([os.path.join(caminho, f) for f in os.listdir(caminho) if f.endswith(".csv")])
        elif os.path.isfile(caminho):
            arquivos = [caminho]
        else:
            raise DataIOError(f"Caminho nao encontrado: {caminho}")

        for arquivo in arquivos:
            try:
                with open(arquivo, "r", encoding="utf-8") as f:
                    if tem_header:
                        reader = csv.DictReader(f, delimiter=separador)
                        for row in reader:
                            registros.append(dict(row))
                    else:
                        reader = csv.reader(f, delimiter=separador)
                        for row in reader:
                            registros.append({f"col_{i}": v for i, v in enumerate(row)})
            except FileNotFoundError:
                raise DataIOError(f"Arquivo nao encontrado: {arquivo}")

        return registros

    def ler(self, dataset_id: str) -> List[Dict[str, Any]]:
        """Le um dataset pelo seu ID logico no catalogo."""
        if dataset_id not in self._catalogo:
            raise DataIOError(f"Dataset '{dataset_id}' nao encontrado no catalogo.")

        dataset_config = self._catalogo[dataset_id]
        caminho = self._resolver_caminho(dataset_config["caminho"])
        formato = dataset_config["formato"]
        opcoes = dataset_config.get("opcoes", {})

        self._logger.info("Lendo dataset '%s' de '%s' (formato: %s)", dataset_id, caminho, formato)

        if formato == "json":
            dados = self._ler_json(caminho)
        elif formato == "csv":
            dados = self._ler_csv(caminho, opcoes)
        else:
            raise DataIOError(f"Formato '{formato}' nao suportado.")

        self._logger.info("Dataset '%s' carregado com %d registros.", dataset_id, len(dados))
        return dados

    def escrever(self, dados: List[Dict[str, Any]], dataset_id: str) -> None:
        """Escreve uma lista de dicionarios no destino definido pelo ID logico no catalogo."""
        if dataset_id not in self._catalogo:
            raise DataIOError(f"Dataset '{dataset_id}' nao encontrado no catalogo.")

        dataset_config = self._catalogo[dataset_id]
        caminho = self._resolver_caminho(dataset_config["caminho"])
        modo = dataset_config.get("modo", "overwrite")

        self._logger.info("Escrevendo dataset '%s' em '%s' (modo: %s)", dataset_id, caminho, modo)

        try:
            if modo == "overwrite" and os.path.isdir(caminho):
                for f in os.listdir(caminho):
                    os.remove(os.path.join(caminho, f))

            os.makedirs(caminho, exist_ok=True)
            arquivo_saida = os.path.join(caminho, "top_10_clientes.csv")

            if not dados:
                self._logger.warning("Nenhum dado para escrever em '%s'.", dataset_id)
                return

            fieldnames = list(dados[0].keys())
            with open(arquivo_saida, "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=";")
                writer.writeheader()
                writer.writerows(dados)

            self._logger.info("Dataset '%s' salvo com sucesso em '%s'.", dataset_id, arquivo_saida)
        except Exception as e:
            raise DataIOError(f"Erro ao escrever dataset '{dataset_id}' em '{caminho}': {e}")
