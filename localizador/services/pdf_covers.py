"""Geração das capas (PDF) de arquivo passivo de alunos e servidores."""

import os

from fpdf import FPDF
from fpdf.enums import XPos, YPos

MARGEM_ESQUERDA = 20
MARGEM_TOPO = 30
ALTURA_LINHA = 8
LARGURA_CAMPO = 80
LARGURA_PAGINA = 210
POSICAO_Y_NOME = 200

TIPOS_CONTRATO = {"E": "EFETIVA", "T": "TEMPORÁRIO"}

_DIRETORIO_APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (regular, negrito). O 1º par que existir na máquina é usado (acentos e símbolos completos).
# Para garantir o mesmo resultado em qualquer servidor, copie DejaVuSans.ttf e
# DejaVuSans-Bold.ttf para localizador/fonts/.
_FONTES_CANDIDATAS = [
    (os.path.join(_DIRETORIO_APP, "fonts", "DejaVuSans.ttf"),
     os.path.join(_DIRETORIO_APP, "fonts", "DejaVuSans-Bold.ttf")),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ("/usr/share/fonts/dejavu/DejaVuSans.ttf",
     "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"),
    ("C:\\Windows\\Fonts\\arial.ttf", "C:\\Windows\\Fonts\\arialbd.ttf"),
    ("/Library/Fonts/Arial.ttf", "/Library/Fonts/Arial Bold.ttf"),
    ("/System/Library/Fonts/Supplemental/Arial.ttf",
     "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
]


class PDFCapaBase(FPDF):
    """FPDF sem cabeçalho/rodapé, com fonte Unicode quando disponível."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fonte = "Helvetica"       # fonte padrão do PDF (só Latin-1)
        self.suporta_unicode = False
        self._registrar_fonte()

    def header(self):
        pass

    def footer(self):
        pass

    def _registrar_fonte(self):
        for regular, negrito in _FONTES_CANDIDATAS:
            if not os.path.isfile(regular):
                continue
            try:
                self.add_font("CapaFonte", "", regular)
                # Sem a variante "B" registrada, set_font(..., "B") levantaria erro.
                self.add_font("CapaFonte", "B", negrito if os.path.isfile(negrito) else regular)
            except Exception:
                continue
            self.fonte = "CapaFonte"
            self.suporta_unicode = True
            return

    def limpar(self, valor):
        """Texto seguro para a fonte em uso (evita erro com caracteres fora do Latin-1)."""
        valor = "" if valor is None else str(valor)
        if self.suporta_unicode:
            return valor
        return valor.encode("latin-1", "replace").decode("latin-1")

    def usar_fonte(self, estilo="", tamanho=12):
        self.set_font(self.fonte, estilo, tamanho)

    def rotated_text(self, x, y, texto, angulo):
        texto = self.limpar(texto)
        if hasattr(self, "rotation"):
            with self.rotation(angulo, x, y):
                self.text(x, y, texto)
        else:  # versões muito antigas do fpdf2: escreve sem rotação em vez de falhar
            self.text(x, y, texto)


def _novo_pdf():
    pdf = PDFCapaBase(orientation="P", unit="mm", format="A4")
    pdf.set_left_margin(MARGEM_ESQUERDA)
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    return pdf


def _saida(pdf):
    return bytes(pdf.output())


def _desenhar_localizacao(pdf, localizacao):
    texto = pdf.limpar(str(localizacao) if localizacao is not None else "N/A")

    pdf.usar_fonte("B", 60)
    largura = pdf.get_string_width(texto)
    pdf.set_xy(MARGEM_ESQUERDA, MARGEM_TOPO)
    pdf.cell(largura + 2, 25, texto, border=0, align="L")

    # "PASSIVO" na vertical, logo à direita do número (acompanha a largura do número)
    pdf.usar_fonte("B", 16)
    pdf.rotated_text(MARGEM_ESQUERDA + largura + 8, MARGEM_TOPO + 25, "PASSIVO", 90)

    pdf.set_xy(MARGEM_ESQUERDA, MARGEM_TOPO + 45)


def _campo(pdf, rotulo, valor):
    pdf.set_x(MARGEM_ESQUERDA)
    pdf.usar_fonte("", 10)
    pdf.cell(LARGURA_CAMPO, ALTURA_LINHA, pdf.limpar(rotulo), border=0,
             new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
    pdf.usar_fonte("B", 14)
    pdf.multi_cell(LARGURA_CAMPO, ALTURA_LINHA, pdf.limpar(valor or "N/A"), border=0,
                   new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
    pdf.ln(3)


def _bloco_texto(pdf, rotulo, linhas, tamanho_fonte=10):
    if rotulo:
        pdf.set_x(MARGEM_ESQUERDA)
        pdf.usar_fonte("", 10)
        pdf.cell(LARGURA_CAMPO, ALTURA_LINHA, pdf.limpar(rotulo), border=0,
                 new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
    pdf.usar_fonte("", tamanho_fonte)
    for linha in linhas:
        pdf.set_x(MARGEM_ESQUERDA)
        pdf.multi_cell(LARGURA_CAMPO, ALTURA_LINHA - 3, pdf.limpar(linha), border=0,
                       new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
    pdf.ln(5)


def _desenhar_nome(pdf, nome):
    # Fica em y=200, mas desce se o conteúdo acima for maior que o esperado.
    y = max(POSICAO_Y_NOME, pdf.get_y() + 10)
    pdf.usar_fonte("B", 20)
    pdf.set_xy(0, y)
    pdf.multi_cell(LARGURA_PAGINA, ALTURA_LINHA, pdf.limpar(nome), border=0,
                   new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")


def gerar_capa_aluno(aluno, pendencias):
    """Retorna os bytes do PDF da capa do aluno."""
    pdf = _novo_pdf()
    _desenhar_localizacao(pdf, aluno.localizacao_arquivo)

    _campo(pdf, "SIGEEC - CÓDIGO PESSOA", str(aluno.cod_sistema) if aluno.cod_sistema else None)
    _campo(pdf, "CPF", aluno.cpf)

    if pendencias:
        linhas = [f"- {p.tipo_pendencia}: {p.descricao}" for p in pendencias]
    else:
        linhas = ["Nenhuma pendência."]
    _bloco_texto(pdf, "PENDÊNCIAS:", linhas)

    _desenhar_nome(pdf, aluno.nome_aluno)
    return _saida(pdf)


def gerar_capa_profissional(profissional, contratos):
    """
    Retorna os bytes do PDF da capa do servidor.

    ``contratos`` deve vir ordenada do mais recente para o mais antigo.
    """
    contrato_recente = contratos[0] if contratos else None

    pdf = _novo_pdf()
    _desenhar_localizacao(pdf, profissional.localizacao_arquivo)

    _campo(pdf, "CPF", profissional.cpf)
    _campo(pdf, "PROFISSÃO/CARGO", contrato_recente.funcao if contrato_recente else None)

    if contrato_recente:
        admissao = f"ADMISSÃO {contrato_recente.dt_inicial.strftime('%d/%m/%Y')}"
        if contrato_recente.tipo_contrato:
            tipo = contrato_recente.tipo_contrato.upper()
            admissao += f"; {TIPOS_CONTRATO.get(tipo, tipo)}"
        _bloco_texto(pdf, "", [admissao], tamanho_fonte=8)

    _bloco_texto(pdf, "OBSERVAÇÕES:", [profissional.observacoes or "Nenhuma observação."])

    _desenhar_nome(pdf, profissional.nome_profissional)
    return _saida(pdf)
