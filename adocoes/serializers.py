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
    class Meta:
        model = SolicitacaoAdocao
        fields = ['id', 'animal', 'usuario', 'respostas', 'status', 'criado_em']
        read_only_fields = ['usuario', 'status', 'criado_em']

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