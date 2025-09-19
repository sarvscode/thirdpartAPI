package com.example.ThirdPartyApi_weather;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.autoconfigure.jdbc.DataSourceAutoConfiguration;

@SpringBootApplication(exclude = {DataSourceAutoConfiguration.class})
public class ThirdPartyApiWeatherApplication {

	public static void main(String[] args) {
		SpringApplication.run(ThirdPartyApiWeatherApplication.class, args);
	}

}
