from django.db import models
from django.utils import timezone

class Animal(models.Model):
    STATUS = (
        ('disponivel','disponivel'),
        ('em_processo','em_processo'),
        ('adotado','adotado'),
        )
    
    nome = models.CharField(max_length=255, default= 'Desconhecido')

    especie = models.CharField(max_length=255, default= 'Desconhecido')

    raca = models.CharField(max_length=255, default= 'Desconhecido')

    idade = models.CharField(max_length=255, default= 'Desconhecido')

    descricao = models.TextField(max_length=255, )

    # Perfil detalhado (todos opcionais: animais antigos ficam em branco)
    SEXO = (('macho', 'macho'), ('femea', 'femea'))
    PORTE = (('pequeno', 'pequeno'), ('medio', 'medio'), ('grande', 'grande'))
    SIM_NAO = (('sim', 'sim'), ('nao', 'nao'))
    SIM_NAO_PARCIAL = (('sim', 'sim'), ('parcial', 'parcial'), ('nao', 'nao'))

    sexo = models.CharField(max_length=10, choices=SEXO, blank=True, default='')
    porte = models.CharField(max_length=10, choices=PORTE, blank=True, default='')
    vacinado = models.CharField(max_length=10, choices=SIM_NAO_PARCIAL, blank=True, default='')
    castrado = models.CharField(max_length=10, choices=SIM_NAO, blank=True, default='')
    vermifugado = models.CharField(max_length=10, choices=SIM_NAO_PARCIAL, blank=True, default='')
    condicoes_saude = models.CharField(max_length=255, blank=True, default='')
    cuidados = models.CharField(max_length=255, blank=True, default='')
    # Traços separados por vírgula, ex.: "Dócil, Brincalhão"
    personalidade = models.CharField(max_length=255, blank=True, default='')
    historia = models.TextField(max_length=1000, blank=True, default='')

    status_adocao = models.CharField(max_length=50, choices=STATUS)
    
    ong = models.ForeignKey(
        'users.Ong',
        on_delete=models.CASCADE,
        verbose_name="ONG",
        null=False
    )
    criado_em = models.DateTimeField(null=False, default=timezone.now)

    class Meta:
        verbose_name = "Animal"
        verbose_name_plural = "Animais"
        ordering = ['-criado_em', '-id']

class Adocao(models.Model):
    animal = models.ForeignKey(
            'adocoes.Animal',
            on_delete=models.CASCADE, 
            verbose_name="ÀNIMAL",
            null=True 
       )

    ong = models.ForeignKey(
            'users.Ong',
            on_delete=models.SET_NULL, 
            verbose_name="ONG",
            null=True
           )

    usuario = models.ForeignKey(
            'users.User',
            on_delete=models.SET_NULL, 
            verbose_name="Usuario",
            null=True
        )
       
    data_adocao = models.DateTimeField(null=False, default=timezone.now)

    class Meta:
        verbose_name = "Adoção"
        verbose_name_plural = "Adoções"

class AnimalFoto(models.Model):
    """Uma foto de um animal para adoção. Cada animal pode ter várias."""

    animal = models.ForeignKey(
        'adocoes.Animal',
        on_delete=models.CASCADE,
        related_name='fotos',
    )
    midia_path = models.CharField(max_length=255)  # URL pública no bucket pet-photos
    ordem = models.PositiveIntegerField(default=1)  # 1 = foto de capa
    criado_em = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['ordem', 'id']

    def __str__(self):
        return f'Foto {self.ordem} do animal {self.animal_id}'

class SolicitacaoAdocao(models.Model):
    """Pedido de adoção feito por um usuário para um animal (o formulário do app)."""

    STATUS = (
        ('pendente', 'pendente'),
        ('aprovada', 'aprovada'),
        ('recusada', 'recusada'),
    )

    animal = models.ForeignKey('adocoes.Animal', on_delete=models.CASCADE, related_name='solicitacoes')
    usuario = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='solicitacoes_adocao')
    respostas = models.JSONField()  # respostas do formulário, como o app envia
    status = models.CharField(max_length=20, choices=STATUS, default='pendente')
    criado_em = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Solicitação de adoção"
        verbose_name_plural = "Solicitações de adoção"
        ordering = ['-criado_em']
        constraints = [
            models.UniqueConstraint(fields=['animal', 'usuario'], name='uma_solicitacao_por_animal_e_usuario'),
        ]