def project_info(request):
    return {
        "project_stage": "ПР14 · Пользователи",
        "can_manage_catalog": request.user.has_perm("web_experiments.manage_catalog"),
    }
