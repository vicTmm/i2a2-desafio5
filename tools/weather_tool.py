import requests

class WeatherTool:
    def _run(self, latitude: float, longitude: float) -> str:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current_weather": "true",
            "daily": ["weathercode", "temperature_2m_max", "temperature_2m_min", "precipitation_sum", "windspeed_10m_max"],
            "timezone": "auto"
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            current = data.get("current_weather", {})
            daily = data.get("daily", {})
            
            weather_codes = {
                0: "Céu limpo",
                1: "Predominantemente limpo",
                2: "Parcialmente nublado",
                3: "Nublado",
                45: "Nevoeiro",
                48: "Nevoeiro com geada",
                51: "Garoa leve",
                53: "Garoa moderada",
                55: "Garoa densa",
                61: "Chuva fraca",
                63: "Chuva moderada",
                65: "Chuva forte",
                71: "Neve fraca",
                73: "Neve moderada",
                75: "Neve forte",
                80: "Pancadas de chuva fracas",
                81: "Pancadas de chuva moderadas",
                82: "Pancadas de chuva violentas",
                95: "Tempestade",
                96: "Tempestade com granizo fraco",
                99: "Tempestade com granizo forte"
            }
            
            code = current.get("weathercode", -1)
            condition = weather_codes.get(code, "Condição desconhecida")
            
            wind_speed = current.get("windspeed", 0)
            temp = current.get("temperature", 0)
            
            precip_today = daily.get("precipitation_sum", [0])[0]
            max_wind_today = daily.get("windspeed_10m_max", [0])[0]
            
            report = (
                f"Clima atual: {condition}, Temperatura: {temp}°C, Velocidade do Vento: {wind_speed} km/h.\n"
                f"Previsão para hoje: Precipitação total: {precip_today}mm, Vento Máximo: {max_wind_today} km/h."
            )
            return report
            
        except Exception as e:
            return f"Erro ao buscar dados meteorológicos: {str(e)}"
