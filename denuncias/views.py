from django.db import transaction
from django.db.models import Q
from denuncias.models import Denuncias, DenunciaFoto
from denuncias.serializers import DenunciasSerializer
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets,generics
from rest_framework import permissions
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from .filters import DenunciasFilter
from .permissions import DenunciasPermission, cidade_da_ong
from midias.storage import enviar_fotos, checar_limite, criar_fotos

class DenunciasViewset(viewsets.ModelViewSet):
    serializer_class = DenunciasSerializer
    queryset = Denuncias.objects.all().prefetch_related('fotos')

    # multipart para enviar as fotos; JSON continua valendo (ex.: PATCH sem foto)
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    filter_backends = [DjangoFilterBackend]

    filterset_class = DenunciasFilter

    def get_queryset(self):
        """
        Cada perfil enxerga só o que pode mexer:
        - admin: todas as denúncias
        - ONG: as da própria região (cidade do usuário da ONG), as que ela já assumiu e as que ela mesma criou
        - usuário comum: só as dele
        """
        queryset = super().get_queryset()
        user = self.request.user

        if user.is_superuser:
            return queryset

        if getattr(user, 'tipo', None) == 'ong':
            filtro = Q(usuario=user) | Q(ong__usuario=user)
            cidade = cidade_da_ong(user)
            if cidade:
                filtro |= Q(cidade__iexact=cidade)
            return queryset.filter(filtro)

        return queryset.filter(usuario=user)

    def perform_create(self, serializer):
        # bloqueia o usuario de poder colocar a denuncia ja com uma ong pre pronta, alem de proibir alguem de colocar outro id de usuario apra aquela denuncia
        arquivos = serializer.validated_data.pop('fotos')
        urls = enviar_fotos(arquivos, f'denuncias/{self.request.user.id}')
        with transaction.atomic():
            denuncia = serializer.save(usuario=self.request.user, ong=None, status='aberto')
            criar_fotos(DenunciaFoto, 'denuncia', denuncia, urls)

    def perform_update(self, serializer):
        # fotos enviadas no PUT/PATCH sao ADICIONADAS as que ja existem (limite total de 5)
        arquivos = serializer.validated_data.pop('fotos', [])
        denuncia = serializer.instance
        checar_limite(denuncia.fotos.count(), len(arquivos))
        urls = enviar_fotos(arquivos, f'denuncias/{denuncia.usuario_id or self.request.user.id}')
        with transaction.atomic():
            serializer.save()
            criar_fotos(DenunciaFoto, 'denuncia', denuncia, urls)

    permission_classes = [permissions.IsAuthenticated, DenunciasPermission]