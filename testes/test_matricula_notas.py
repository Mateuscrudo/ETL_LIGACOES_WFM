import unittest

import pandas as pd

from regex_utils import extrair_matricula, extrair_matricula_complemento, matricula_valida
from etl import preencher_matricula_nota, preencher_matricula_coluna_n


# Texto, resultado esperado e referência fictícia para identificar o caso.
CASOS_FICTICIOS = [('ADESAO:ZX7001', 'ZX7001', 'campo_demo.xlsx', 'DEMO', 1), ('ADESAOZXR7003', 'ZXR7003', 'campo_demo.xlsx', 'DEMO', 2), ('ADESAO (ZX7004)', 'ZX7004', 'campo_demo.xlsx', 'DEMO', 3), ('ADESAO 7046-ZXR', '7046-ZXR', 'campo_demo.xlsx', 'DEMO', 4), ('ADESAO:  7047-ZX', '7047-ZX', 'campo_demo.xlsx', 'DEMO', 5), ('ADESAO RGI: ZX7008', 'ZX7008', 'campo_demo.xlsx', 'DEMO', 6), ('ADESAO: ---ZX7009', 'ZX7009', 'campo_demo.xlsx', 'DEMO', 7), ('8000007010ADESAO: ZX7010', 'ZX7010', 'campo_demo.xlsx', 'DEMO', 8), ('VULNERAVELADESAO ZXR7011', 'ZXR7011', 'campo_demo.xlsx', 'DEMO', 9)]
CASOS_FICTICIOS += [('SOCIALADESAO: ZXR7012', 'ZXR7012', 'campo_demo.xlsx', 'DEMO', 10), ('SOCIALADESAOZXR7013', 'ZXR7013', 'campo_demo.xlsx', 'DEMO', 11), ('VULNERAVEISADESAO: ZX7014', 'ZX7014', 'campo_demo.xlsx', 'DEMO', 12)]


class MatriculaNotasTests(unittest.TestCase):
    def test_matricula_explicita(self):
        for nota in ("Matr\u00edcula: ZX7001", "matricula - ZX7001"):
            with self.subTest(nota=nota):
                self.assertEqual(extrair_matricula(nota), "ZX7001")

    def test_adesao_explicita(self):
        for nota in ("Ades\u00e3o: 7046-ZX", "adesao - 7046-ZX"):
            with self.subTest(nota=nota):
                self.assertEqual(extrair_matricula(nota), "7046-ZX")

    def test_codigo_sem_contexto(self):
        for nota in ("ABC1234", "PROTOCOLO ABC1234", "EQUIPAMENTO AB123456", "7046-ZXR"):
            with self.subTest(nota=nota):
                self.assertIsNone(extrair_matricula(nota))

    def test_outros_codigos(self):
        self.assertIsNone(extrair_matricula("OS ABC1234; protocolo XYZ9876; equipamento AB123456"))
        self.assertIsNone(extrair_matricula("Adesao pendente; protocolo ABC1234"))
        self.assertIsNone(extrair_matricula("SEMADESAO ABC1234"))

    def test_nota_vazia(self):
        for nota in (None, pd.NA, float("nan"), "", "   "):
            with self.subTest(nota=nota):
                self.assertIsNone(extrair_matricula(nota))

    def test_matricula_junto_de_outros_codigos(self):
        self.assertEqual(extrair_matricula("OS ABC1234; Matricula: ZX7001; protocolo XYZ9876"), "ZX7001")

    def test_formatos_reais(self):
        for nota, esperado, arquivo, aba, linha in CASOS_FICTICIOS:
            with self.subTest(arquivo=arquivo, aba=aba, linha=linha):
                self.assertEqual(extrair_matricula(nota), esperado)

    def test_identificacoes_conflitantes(self):
        self.assertIsNone(extrair_matricula("Adesao ZX7001; Matricula ZXR7003"))
        self.assertEqual(extrair_matricula("Adesao ZX7001; Matricula ZX7001"), "ZX7001")

    def test_nao_truncar_codigo(self):
        for nota in ("Adesao ZX7015A", "Matricula ABC1234_X", "Adesao ABC1234-XYZ", "Adesao ABC1234/5"):
            with self.subTest(nota=nota):
                self.assertIsNone(extrair_matricula(nota))

    def test_preenchimento_das_notas_preserva_matricula_existente(self):
        df=pd.DataFrame({"Notas de Acatamento": ["ABC1234", "Adesao ZX7001", "Adesao ZXR7003"],
                         "MATRICULA": [None, None, "JA_EXISTENTE"]})
        resultado=preencher_matricula_nota(df)
        self.assertTrue(pd.isna(resultado.loc[0, "MATRICULA"]))
        self.assertEqual(resultado.loc[1, "MATRICULA"], "ZX7001")
        self.assertEqual(resultado.loc[2, "MATRICULA"], "JA_EXISTENTE")

    def test_oito_formatos_autorizados(self):
        for codigo in ("AB1234", "ABC1234", "AB12345", "ABC12345",
                       "AB123456", "ABC123456", "1234-AB", "7046-ZXR"):
            with self.subTest(codigo=codigo):
                self.assertEqual(extrair_matricula("ADESAO: " + codigo), codigo)
                self.assertEqual(extrair_matricula_complemento(codigo), codigo)
                self.assertTrue(matricula_valida(codigo))

    def test_formatos_fora_da_lista_nao_ampliados(self):
        for codigo in ("A1234", "AB123", "ABC123", "ABCD1234", "AB1234567",
                       "ABC1234567", "123-AB", "12345-AB", "1234-ABCD", "7046-ZXRN",
                       "ABC1234-XYZ", "ABC1234/5", "ABC1234_X", "1234-AB-C"):
            with self.subTest(codigo=codigo):
                self.assertIsNone(extrair_matricula("ADESAO: " + codigo))
                self.assertIsNone(extrair_matricula_complemento(codigo))

    def test_regra_complemento_preservada(self):
        self.assertEqual(extrair_matricula_complemento("ABC1234"), "ABC1234")
        df=pd.DataFrame({"Complemento": ["ABC1234"], "MATRICULA": [None]})
        self.assertEqual(preencher_matricula_coluna_n(df).loc[0, "MATRICULA"], "ABC1234")


if __name__ == "__main__":
    unittest.main()
