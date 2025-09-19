package com.example.ThirdPartyApi_weather.Service;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import com.example.ThirdPartyApi_weather.entity.WeatherResponse;

@Service
public class WeatherSer {
	
     @Value ("${weather.api.key}")
    private String apikey;
     private final String apiURL="https://api.openweathermap.org/data/2.5/weather?q={city}&appid={apikey}&units=metric";
     
     public WeatherResponse getWeather(String city) {
     RestTemplate restTem=new RestTemplate();
     
 return  restTem.getForObject(apiURL,WeatherResponse.class,city,apikey );
     
     }
     
}
