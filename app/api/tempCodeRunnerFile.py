@cache_page(60)
    def list(request):
        print("VIEW EXECUTED")
        return JsonResponse({"time": time.time()})