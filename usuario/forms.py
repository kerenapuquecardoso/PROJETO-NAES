from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django import forms


# Crie uma classe de formulário para o cadastro de usuários
# A herança é feita para poder tornar o email único e obrigatório
# E outros campos, se necessário
class UsuarioCadastroForm(UserCreationForm):


    email = forms.EmailField(required=True, help_text="Informe um email válido.")
    cpf = forms.CharField(max_length=11, required=True, help_text="Informe um CPF válido sem pontos ou traços.")


    # Define o model e os fields que vão aparecer na tela
    class Meta:
        model = User
        # Esses dois passwords são para verificar se as senhas são iguais
        fields = ['username', 'email', 'password1', 'password2']


    # O metodo clean no forms serve de validação para os campos
    def clean_email(self):
        # recebe o email do formulário
        email = self.cleaned_data.get('email')
        # Verifica se já existe algum usuário com este email
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Este email já está em uso.")
        return email


    def clean_cpf(self):
        cpf = self.cleaned_data.get('cpf')
        # Remove caracteres não numéricos
        cpf = ''.join(filter(str.isdigit, cpf))

        # Verifica se o CPF já está em uso
        if User.objects.filter(username=cpf).exists():
            raise forms.ValidationError("Este CPF já está em uso.")

        # Verifica se o CPF é válido
        if len(cpf) != 11 or cpf == cpf[0] * 11:
            raise forms.ValidationError("CPF inválido.")

        soma = sum(int(cpf[i]) * (10 - i) for i in range(9))
        digito1 = (soma * 10 % 11) % 10

        soma = sum(int(cpf[i]) * (11 - i) for i in range(10))
        digito2 = (soma * 10 % 11) % 10

        if not cpf.endswith(f"{digito1}{digito2}"):
            raise forms.ValidationError("CPF inválido.")

        return cpf
