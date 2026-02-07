"""Script para analisar vendas em euros.

A estrutura foi separada em camadas simples para facilitar futura evolução para API:
- parsing/validação de input
- lógica de cálculo
- formatação/apresentação
"""

from dataclasses import asdict, dataclass
from typing import Iterable, List


class ValidationError(ValueError):
    """Erro de validação de dados de entrada."""


@dataclass(frozen=True)
class SalesSummary:
    """Representa o resultado do cálculo de vendas."""

    total: float
    media: float
    maior_valor: float
    quantidade: int

    def to_dict(self) -> dict:
        """Retorna resultado em formato dicionário (útil para futura API)."""
        return asdict(self)


def parse_sales_input(raw_input: str) -> List[float]:
    """Converte texto de entrada numa lista de vendas com validação.

    Espera valores separados por vírgula, por exemplo: "10, 20.5, 30".
    """
    if raw_input is None:
        raise ValidationError("A entrada não pode ser nula.")

    normalized_input = raw_input.strip()
    if not normalized_input:
        raise ValidationError("Introduz pelo menos um valor de venda.")

    sales: List[float] = []
    for position, raw_value in enumerate(normalized_input.split(","), start=1):
        candidate = raw_value.strip()
        if not candidate:
            raise ValidationError(
                f"Valor vazio na posição {position}. Remove vírgulas a mais."
            )

        try:
            value = float(candidate)
        except ValueError as exc:
            raise ValidationError(
                f"Valor inválido na posição {position}: '{candidate}'."
            ) from exc

        # Neste cenário, vendas negativas são consideradas inválidas.
        if value < 0:
            raise ValidationError(
                f"Valor negativo na posição {position}: {value}."
            )

        sales.append(value)

    return sales


def calculate_sales_summary(sales: Iterable[float]) -> SalesSummary:
    """Calcula métricas de vendas sem dependência de I/O (core de negócio)."""
    sales_list = list(sales)
    if not sales_list:
        raise ValidationError("A lista de vendas não pode estar vazia.")

    total = sum(sales_list)
    quantity = len(sales_list)
    average = total / quantity
    max_sale = max(sales_list)

    return SalesSummary(
        total=total,
        media=average,
        maior_valor=max_sale,
        quantidade=quantity,
    )


def format_sales_summary(summary: SalesSummary) -> str:
    """Transforma o resultado num texto legível para terminal/UI."""
    return (
        "\nResumo de Vendas\n"
        "--------------------\n"
        f"Quantidade de vendas: {summary.quantidade}\n"
        f"Total de vendas: {summary.total:.2f} €\n"
        f"Média de vendas: {summary.media:.2f} €\n"
        f"Maior venda: {summary.maior_valor:.2f} €"
    )


def analyze_sales(raw_input: str) -> SalesSummary:
    """Use-case reutilizável por CLI hoje e API amanhã."""
    sales = parse_sales_input(raw_input)
    return calculate_sales_summary(sales)


def main() -> None:
    """Ponto de entrada da versão CLI."""
    user_input = input(
        "Introduz os valores das vendas em euros (separados por vírgula): "
    )

    try:
        summary = analyze_sales(user_input)
        print(format_sales_summary(summary))
    except ValidationError as error:
        print(f"Erro de validação: {error}")


if __name__ == "__main__":
    main()
