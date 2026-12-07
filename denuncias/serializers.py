from denuncias.models import Denuncias

from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied

from users.models import Ong

from midias.serializers import FotoSerializer, campo_fotos

class DenunciasSerializer(serializers.ModelSerializer):
    condicao = serializers.ListField(
        child=serializers.ChoiceField(
            choices=[choice[0] for choice in Denuncias.CONDICAO_CHOICES]
        )
    )

    # ENTRADA: arquivos de imagem (multipart). SAIDA: lista [{id, url, ordem}].
    fotos = campo_fotos()

    class Meta:
        model = Denuncias
        fields = '__all__'
        read_only_fields = ['usuario']

    def validate(self, attrs):
        # Na criação é obrigatório mandar pelo menos 1 foto.
        if self.instance is None:
            if not attrs.get('fotos'):
                raise serializers.ValidationError({'fotos': 'Envie pelo menos uma foto do animal.'})
            return attrs

        self._validar_atendimento(attrs)
        return attrs

    def _validar_atendimento(self, attrs):
        """
        Só a ONG responsável mexe em "status" e "ong" (o fluxo do atendimento).
        O dono da denúncia pode editar os dados do animal, mas nunca a situação nem a ONG.
        """
        user = self.context['request'].user
        if user.is_superuser:
            return

        denuncia = self.instance
        status = attrs.get('status', denuncia.status)
        ong = attrs.get('ong', denuncia.ong)
        ong_id = ong.pk if ong else None

        # Não mudou nada de atendimento: edição comum dos dados.
        if status == denuncia.status and ong_id == denuncia.ong_id:
            return

        eh_a_ong = (
            getattr(user, 'tipo', None) == 'ong'
            and ong_id is not None
            and Ong.objects.filter(pk=ong_id, usuario=user).exists()
        )
        if not eh_a_ong:
            raise PermissionDenied('Somente a ONG responsável pode alterar o atendimento desta denúncia.')

        aceitando = denuncia.status == 'aberto' and status == 'atendimento' and denuncia.ong_id in (None, ong_id)
        finalizando = denuncia.status == 'atendimento' and status == 'finalizado' and denuncia.ong_id == ong_id
        if not (aceitando or finalizando):
            raise PermissionDenied('Esta alteração de situação não é permitida.')

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['fotos'] = FotoSerializer(instance.fotos.all(), many=True).data
        return data