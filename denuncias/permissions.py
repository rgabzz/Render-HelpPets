from rest_framework import permissions


def cidade_da_ong(user):
    """
    Região da ONG = cidade cadastrada no usuário dono da ONG
    (é a mesma regra do filtro ?cidade= da listagem de animais).
    Retorna None se o usuário não for ONG ou se não tiver cidade cadastrada.
    """
    if getattr(user, 'tipo', None) != 'ong':
        return None
    cidade = (user.cidade or '').strip()
    return cidade or None


def denuncia_na_regiao_da_ong(user, denuncia):
    """True se a denúncia é da região da ONG ou se a ONG já assumiu o atendimento dela."""
    cidade = cidade_da_ong(user)
    if cidade and (denuncia.cidade or '').strip().casefold() == cidade.casefold():
        return True
    return denuncia.ong_id is not None and denuncia.ong.usuario_id == user.id


class DenunciasPermission(permissions.BasePermission):

    def has_permission(self, request, view):
        """
        Controle de acesso geral (Antes de pegar o objeto do banco)
        """

        # Se for POST (Criação), qualquer usuário autenticado pode (ou mude para True se for público)
        if request.method == 'POST':
            return request.user and request.user.is_authenticated

        return True


    def has_object_permission(self, request, view, obj):
        """
        Controle de acesso ao objeto específico (Denúncia já existente)

        A listagem já vem filtrada pelo get_queryset da view; aqui fica a regra por ação.
        """

        perm_dono = (obj.usuario_id == request.user.id)
        perm_ong_regiao = denuncia_na_regiao_da_ong(request.user, obj)
        perm_admin = request.user.is_superuser

        # 1. GET - Dono, ONG da região da denúncia e superuser
        if request.method in permissions.SAFE_METHODS:
            return perm_dono or perm_ong_regiao or perm_admin

        # 2. PUT e PATCH - ONG da região e superuser; o dono só enquanto a denúncia está aberta
        #    (a troca de status/ONG é controlada no serializer: o dono nunca pode mexer nisso)
        if request.method in ('PUT', 'PATCH'):
            return perm_admin or perm_ong_regiao or (perm_dono and obj.status == 'aberto')

        # 3. DELETE - ONG da região (apagar denúncia falsa), superuser;
        #    o dono só enquanto a denúncia está aberta
        if request.method == 'DELETE':
            return perm_admin or perm_ong_regiao or (perm_dono and obj.status == 'aberto')

        return False
