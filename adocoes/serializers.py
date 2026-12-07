import json

from adocoes.models import Animal,Adocao, SolicitacaoAdocao

from rest_framework import serializers

from midias.serializers import FotoSerializer, campo_fotos

class AnimalSerializer(serializers.ModelSerializer):
    # ENTRADA: arquivos de imagem (multipart). SAIDA: lista [{id, url, ordem}].
    fotos = campo_fotos()

    class Meta:
        model = Animal
        fields = '__all__'
        read_only_fields = ['ong']

    def validate(self, attrs):
        # No cadastro do animal é obrigatório mandar pelo menos 1 foto.
        if self.instance is None and not attrs.get('fotos'):
            raise serializers.ValidationError({'fotos': 'Envie pelo menos uma foto do animal.'})
        return attrs

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['fotos'] = FotoSerializer(instance.fotos.all(), many=True).data
        return data
    
class AdocaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Adocao
        fields = '__all__'
        read_only_fields = ['ong']

class SolicitacaoAdocaoSerializer(serializers.ModelSerializer):
    animal_nome = serializers.CharField(source='animal.nome', read_only=True)
    contato_ong = serializers.SerializerMethodField()

    class Meta:
        model = SolicitacaoAdocao
        fields = ['id', 'animal', 'animal_nome', 'usuario', 'respostas', 'status', 'criado_em', 'contato_ong']
        read_only_fields = ['usuario', 'status', 'criado_em']

    def get_contato_ong(self, obj):
        """
        Contato da ONG, para o usuário falar com ela depois da aprovação.
        Só aparece quando a solicitação está "aprovada" e SOMENTE para quem fez o pedido
        (para a ONG, o admin e qualquer outro caso vem null).
        """
        request = self.context.get('request')
        if request is None or obj.status != 'aprovada' or obj.usuario_id != request.user.id:
            return None

        ong = obj.animal.ong
        responsavel = ong.usuario
        return {
            'nome': responsavel.get_full_name().strip() or responsavel.username,
            'descricao': ong.descricao,
            'telefone': responsavel.telefone,
            'email': responsavel.email,
            'instagram': ong.instagram,
            'endereco': ong.endereco,
        }

    def validate_respostas(self, value):
        if not isinstance(value, dict) or not value:
            raise serializers.ValidationError('Envie as respostas do formulário.')
        if len(json.dumps(value)) > 20000:
            raise serializers.ValidationError('As respostas são grandes demais.')
        return value

    def validate(self, attrs):
        user = self.context['request'].user
        animal = attrs['animal']
        if animal.status_adocao != 'disponivel':
            raise serializers.ValidationError({'animal': 'Este animal não está disponível para adoção.'})
        if animal.ong.usuario_id == user.id:
            raise serializers.ValidationError({'animal': 'A ONG não pode solicitar a adoção do próprio animal.'})
        if SolicitacaoAdocao.objects.filter(animal=animal, usuario=user).exists():
            raise serializers.ValidationError({'animal': 'Você já registrou um pedido para este animal.'})
        return attrs


class SolicitacaoStatusSerializer(serializers.ModelSerializer):
    """Na edição só o status muda (a ONG dona aprova ou recusa)."""

    class Meta:
        model = SolicitacaoAdocao
        fields = ['status']

    def to_representation(self, instance):
        return SolicitacaoAdocaoSerializer(instance, context=self.context).data