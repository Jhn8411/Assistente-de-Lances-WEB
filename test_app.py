import unittest
from main import valida_nome, valida_url

class TestValidacoesAssistente(unittest.TestCase):

    def test_valida_nome_correto(self):
        # Testa nomes que DEVEM ser aceitos
        self.assertTrue(valida_nome("Pablo Ferreira"))
        self.assertTrue(valida_nome("Ana"))
        self.assertTrue(valida_nome("João da Silva")) # Testa acentuação e espaços

    def test_valida_nome_incorreto(self):
        # Testa nomes que DEVEM ser recusados
        self.assertFalse(valida_nome("Ab")) # Menos de 3 letras
        self.assertFalse(valida_nome("Pablo123")) # Contém números
        self.assertFalse(valida_nome("Maria!")) # Contém caracteres especiais

    def test_valida_url_correta(self):
        # Testa URLs válidas
        self.assertTrue(valida_url("http://www.exemplo.com"))
        self.assertTrue(valida_url("https://meusite.com.br/produto/123"))

    def test_valida_url_incorreta(self):
        # Testa URLs inválidas
        self.assertFalse(valida_url("www.exemplo.com")) # Faltando o http://
        self.assertFalse(valida_url("apenas_um_texto"))

if __name__ == '__main__':
    unittest.main()