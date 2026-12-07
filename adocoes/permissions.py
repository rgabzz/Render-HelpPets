from rest_framework import permissions

class AnimalPermissions(permissions.BasePermission):    

    def has_permission(self, request, view):
        """
            Controle de acesso geral (Antes de pegar o objeto do banco)
        """

        perm_ong = (getattr(request.user, 'tipo', None) == 'ong')
        perm_admin = (request.user.is_superuser)
        
        # Se for POST (Criação), apenas ONGs ou Admins do sistema
        if request.method == 'POST':
            return perm_ong or perm_admin

        return True

    def has_object_permission(self, request, view, obj):
        """
            Controle de acesso ao objeto específico (Denúncia já existente)
        """

        perm_dono = (obj.ong.usuario == request.user)
        perm_ong = (getattr(request.user, 'tipo', None) == 'ong')
        perm_admin = (request.user.is_superuser)

        # 1. GET - Todos os Usuários
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated

        # 2. PUT e PATCH - Apenas ONGs ou Admins do sistema
        if request.method == 'PUT' or  request.method == 'PATCH': 
            return perm_dono or perm_admin

        # 3. DELETE - ONG dona (só se estiver disponível) ou Superuser
        if request.method == 'DELETE':
            return perm_admin or (perm_dono and obj.status_adocao == 'disponivel')
        
class AdocoesPermissions(permissions.BasePermission):    

    def has_permission(self, request, view):
        """
            Controle de acesso geral (Antes de pegar o objeto do banco)
        """

        perm_ong = (getattr(request.user, 'tipo', None) == 'ong')
        perm_admin = (request.user.is_superuser)
        
        # Se for POST (Criação), apenas ONGs ou Admins do sistema
        if request.method == 'POST':
            return perm_ong or perm_admin

        return True

    def has_object_permission(self, request, view, obj):
        """
            Controle de acesso ao objeto específico (Adoção já existente)
        """

        perm_admin = (request.user.is_superuser)
        perm_ong = (getattr(request.user, 'tipo', None) == 'ong')
        perm_dono = (obj.usuario == request.user)

        # 1. GET - Apenas Admins
        if request.method in permissions.SAFE_METHODS:
            return perm_admin or perm_ong or perm_dono

        # 2. PUT, PATCH e DELETE - Apenas Admins
        if request.method in ('PUT','PATCH','DELETE'): 
            return perm_admin
