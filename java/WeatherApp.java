
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;

public class WeatherApp {

    public static void main(String[] args) {

        try {
            if (args.length != 2) {
                System.out.println("Latitude and longitude required");
                System.exit(1);
            }

            double latitude = Double.parseDouble(args[0]);
            double longitude = Double.parseDouble(args[1]);

            String url =
                "https://api.open-meteo.com/v1/forecast"
                + "?latitude=" + latitude
                + "&longitude=" + longitude
                + "&current=temperature_2m,"
                + "relative_humidity_2m,"
                + "apparent_temperature,"
                + "weather_code,"
                + "wind_speed_10m"
                + "&daily=weather_code,"
                + "temperature_2m_max,"
                + "temperature_2m_min,"
                + "precipitation_probability_max"
                + "&timezone=auto"
                + "&forecast_days=7";

            HttpClient client = HttpClient.newHttpClient();

            HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(url))
                .GET()
                .build();

            HttpResponse<String> response =
                client.send(
                    request,
                    HttpResponse.BodyHandlers.ofString()
                );

            if (response.statusCode() != 200) {
                System.err.println("Weather API error: "
                    + response.statusCode());
                System.exit(1);
            }

            // Return the API JSON to the Streamlit application.
            System.out.println(response.body());

        } catch (Exception e) {
            System.err.println("Error: " + e.getMessage());
            System.exit(1);
        }
    }
}
