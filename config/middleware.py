"""Qo'shimcha xavfsizlik HTTP sarlavhalari (CSP va h.k.)."""


class SecurityHeadersMiddleware:
    """
    XAVFSIZLIK: Content-Security-Policy (CSP) XSS hujumining oqibatlarini
    cheklaydi: faqat o'z domenimizdan yuklangan skript va uslublarga ruxsat beriladi.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        # Admin panel inline uslub ishlatadi, shuning uchun /admin/ uchun yengilroq siyosat.
        if request.path.startswith("/admin/"):
            csp = "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:"
        else:
            csp = ("default-src 'self'; script-src 'self'; style-src 'self'; "
                   "img-src 'self' data:; object-src 'none'; base-uri 'self'; "
                   "form-action 'self'; frame-ancestors 'none'")
        response["Content-Security-Policy"] = csp
        response["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
        # Autentifikatsiya sahifalari brauzer keshida saqlanmasin
        if request.user.is_authenticated:
            response["Cache-Control"] = "no-store"
        return response
