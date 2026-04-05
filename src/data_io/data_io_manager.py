"""Modulo responsavel pela leitura e escrita de dados via catalogo."""

import glob
import logging
import os
from typing import Any, Dict

import pandas as pd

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

    def ler(self, dataset_id: str) -> pd.DataFrame:
        """Le um dataset pelo seu ID logico no catalogo."""
        if dataset_id not in self._catalogo:
            raise DataIOError(f"Dataset '{dataset_id}' nao encontrado no catalogo.")

        dataset_config = self._catalogo[dataset_id]
        caminho = self._resolver_caminho(dataset_config["caminho"])
        formato = dataset_config["formato"]
        opcoes = dataset_config.get("opcoes", {})

        self._logger.info("Lendo dataset '%s' de '%s' (formato: %s)", dataset_id, caminho, formato)

        try:
            if formato == "json":
                df = pd.read_json(caminho, lines=True)
            elif formato == "csv":
                sep = opcoes.get("sep", ",")
                # Suporte a leitura de multiplos arquivos CSV em um diretorio
                if os.path.isdir(caminho):
                    arquivos = sorted(glob.glob(os.path.join(caminho, "*.csv")))
                    if not arquivos:
                        raise DataIOError(f"Nenhum arquivo CSV encontrado em '{caminho}'.")
                    dfs = [pd.read_csv(arq, sep=sep) for arq in arquivos]
                    df = pd.concat(dfs, ignore_index=True)
                else:
                    df = pd.read_csv(caminho, sep=sep)
            else:
                raise DataIOError(f"Formato '{formato}' nao suportado.")

            self._logger.info("Dataset '%s' carregado com %d registros.", dataset_id, len(df))
            return df
        except DataIOError:
            raise
        except Exception as e:
            raise DataIOError(f"Erro ao ler dataset '{dataset_id}' de '{caminho}': {e}")

    def escrever(self, df: pd.DataFrame, dataset_id: str) -> None:
        """Escreve um DataFrame no destino definido pelo ID logico no catalogo."""
        if dataset_id not in self._catalogo:
            raise DataIOError(f"Dataset '{dataset_id}' nao encontrado no catalogo.")

        dataset_config = self._catalogo[dataset_id]
        caminho = self._resolver_caminho(dataset_config["caminho"])
        formato = dataset_config["formato"]

        self._logger.info("Escrevendo dataset '%s' em '%s' (formato: %s)", dataset_id, caminho, formato)

        try:
            os.makedirs(caminho, exist_ok=True)
            arquivo_saida = os.path.join(caminho, "part-00000.parquet")

            if formato == "parquet":
                df.to_parquet(arquivo_saida, index=False)
            elif formato == "csv":
                arquivo_saida = os.path.join(caminho, "part-00000.csv")
                df.to_csv(arquivo_saida, index=False)
            else:
                raise DataIOError(f"Formato de escrita '{formato}' nao suportado.")

            self._logger.info("Dataset '%s' salvo com sucesso em '%s'.", dataset_id, arquivo_saida)
        except DataIOError:
            raise
        except Exception as e:
            raise DataIOError(f"Erro ao escrever dataset '{dataset_id}' em '{caminho}': {e}")
