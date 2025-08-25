from django.core.management.base import BaseCommand

from okx_trade.services import OkxClient, AIClient


class Command(BaseCommand):
    help = "测试 OKX 与 OpenAI API 可用性"

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("开始测试 OKX ticker..."))
        okx = OkxClient()
        try:
            t = okx.get_ticker("BTC-USDT")
            self.stdout.write(self.style.SUCCESS(f"OKX 可用: {t}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"OKX 测试失败: {e}"))

        self.stdout.write(self.style.NOTICE("开始测试 OpenAI analyze..."))
        ai = AIClient()
        try:
            res = ai.analyze("请以json格式只返回 {\"ok\": true}")
            self.stdout.write(self.style.SUCCESS(f"OpenAI 可用: {res}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"OpenAI 测试失败: {e}"))


