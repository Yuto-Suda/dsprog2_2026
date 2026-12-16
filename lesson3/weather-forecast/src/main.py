
import flet as ft
import requests

# APIのエンドポイント
AREA_URL = "https://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_BASE_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/{}.json"


def main(page: ft.Page):
    page.title = "気象庁週間天気予報"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 30
    page.scroll = ft.ScrollMode.AUTO

    # 地域データ
    area_data = {}

    # --- UI要素の定義 ---
    center_dd = ft.Dropdown(
        label="1. 地方を選択",
        width=250,
        options=[]
    )

    office_dd = ft.Dropdown(
        label="2. 都道府県を選択",
        width=250,
        visible=False,
        options=[]
    )

    result_card = ft.Column(spacing=20)

    # --- 1. 地域リストの初期読み込み ---
    def load_initial_data():
        try:
            res = requests.get(AREA_URL, timeout=10)
            res.raise_for_status()

            area_data.update(res.json())

            options = []

            for code, info in area_data["centers"].items():
                options.append(
                    ft.DropdownOption(
                        key=code,
                        text=info["name"]
                    )
                )

            center_dd.options = options
            page.update()

        except Exception as e:
            result_card.controls.clear()
            result_card.controls.append(
                ft.Text(f"地域データ読み込みエラー: {e}", color=ft.Colors.RED)
            )
            page.update()

    # --- 2. 地方が選ばれた時の処理 ---
    def on_change_center(e):
        center_code = center_dd.value

        if not center_code:
            return

        children = area_data["centers"][center_code]["children"]

        options = []

        for office_code in children:
            name = area_data["offices"][office_code]["name"]

            options.append(
                ft.DropdownOption(
                    key=office_code,
                    text=name
                )
            )

        office_dd.options = options
        office_dd.value = None
        office_dd.visible = True

        result_card.controls.clear()
        page.update()

    # --- 3. 都道府県が選ばれた時の処理 ---
    def on_change_office(e):
        office_code = office_dd.value

        if not office_code:
            return

        try:
            res = requests.get(
                FORECAST_BASE_URL.format(office_code),
                timeout=10
            )
            res.raise_for_status()

            forecast_data = res.json()

            # 週間予報データ
            weekly_series = forecast_data[1]["timeSeries"]

            times = weekly_series[0]["timeDefines"]
            weather_areas = weekly_series[0]["areas"]

            # 選択した予報エリア
            weather_area = weather_areas[0]
            codes = weather_area["weatherCodes"]
            area_name = weather_area["area"]["name"]

            # 気温データ
            temp_areas = weekly_series[1]["areas"]
            temp_area = temp_areas[0]

            mins = temp_area.get("tempsMin", [])
            maxs = temp_area.get("tempsMax", [])

            # UIの再構築
            result_card.controls.clear()

            forecast_row = ft.Row(
                scroll=ft.ScrollMode.ADAPTIVE,
                spacing=15,
                controls=[]
            )

            for i in range(len(times)):

                # 天気コードによる判定
                c = codes[i]

                if c.startswith("1"):
                    icon = ft.Icons.WB_SUNNY
                    color = ft.Colors.ORANGE
                    weather_text = "晴れ"

                elif c.startswith("2"):
                    icon = ft.Icons.CLOUD
                    color = ft.Colors.GREY_600
                    weather_text = "曇り"

                elif c.startswith("3"):
                    icon = ft.Icons.UMBRELLA
                    color = ft.Colors.BLUE
                    weather_text = "雨"

                elif c.startswith("4"):
                    icon = ft.Icons.AC_UNIT
                    color = ft.Colors.LIGHT_BLUE
                    weather_text = "雪"

                else:
                    icon = ft.Icons.CLOUD
                    color = ft.Colors.GREY
                    weather_text = "その他"

                # 気温データの確認
                high = (
                    maxs[i]
                    if i < len(maxs) and maxs[i] != ""
                    else "--"
                )

                low = (
                    mins[i]
                    if i < len(mins) and mins[i] != ""
                    else "--"
                )

                # 日付
                date_text = times[i][:10].replace("-", "/")

                # カード作成
                forecast_row.controls.append(
                    ft.Card(
                        content=ft.Container(
                            content=ft.Column(
                                controls=[
                                    ft.Text(
                                        date_text,
                                        weight=ft.FontWeight.BOLD
                                    ),

                                    ft.Icon(
                                    icon,
                                    color=color,
                                            size=40
                                    ),

                                    ft.Text(
                                        weather_text,
                                        size=12
                                    ),

                                    ft.Column(
                                        controls=[
                                            ft.Text(
                                                f"{high}℃",
                                                color=ft.Colors.RED,
                                                size=18,
                                                weight=ft.FontWeight.BOLD
                                            ),

                                            ft.Text(
                                                f"{low}℃",
                                                color=ft.Colors.BLUE,
                                                size=18,
                                                weight=ft.FontWeight.BOLD
                                            )
                                        ],
                                        spacing=0,
                                        horizontal_alignment=ft.CrossAxisAlignment.CENTER
                                    )
                                ],
                                alignment=ft.MainAxisAlignment.CENTER,
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER
                            ),
                            padding=15,
                            width=130
                        )
                    )
                )

            result_card.controls.append(
                ft.Text(
                    f"【{area_name}】の週間予報",
                    size=24,
                    weight=ft.FontWeight.BOLD
                )
            )

            result_card.controls.append(forecast_row)

            page.update()

        except Exception as err:
            result_card.controls.clear()

            result_card.controls.append(
                ft.Text(
                    f"取得エラー: {err}",
                    color=ft.Colors.RED
                )
            )

            page.update()

    # --- イベントの紐付け ---
    # 新しいFletではDropdownの選択イベントにon_selectを使用
    center_dd.on_select = on_change_center
    office_dd.on_select = on_change_office

    # --- 画面構成 ---
    page.add(
        ft.Column(
            controls=[
                ft.Text(
                    "天気予報アプリ",
                    theme_style=ft.TextThemeStyle.HEADLINE_MEDIUM
                ),

                ft.Row(
                    controls=[
                        center_dd,
                        office_dd
                    ]
                ),

                ft.Divider(),

                result_card
            ]
        )
    )

    # 初期データ読み込み
    load_initial_data()


if __name__ == "__main__":
    ft.run(main)