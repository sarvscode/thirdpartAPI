package com.example.ThirdPartyApi_weather.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;

import com.example.ThirdPartyApi_weather.Service.WeatherSer;
import com.example.ThirdPartyApi_weather.entity.WeatherResponse;

@Controller
public class WeatherController {
	@Autowired
	 WeatherSer  weatherSer ;
@GetMapping("/")
	public String display() {
		return "weather";
	}
	@GetMapping("/getWeather")
	public String show_weather_details(@RequestParam("city") String city ,Model model) 
	{
	WeatherResponse weatherRes	= weatherSer.getWeather(city);
	model.addAttribute("weather", weatherRes);
		return "weather";
	}
}
