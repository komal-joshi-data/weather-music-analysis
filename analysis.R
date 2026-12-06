df <- read.csv(file.choose())
str(df)
head(df)

mean(df$avg_valence[df$is_rainy == 1])   # average valence on rainy days

mean(df$avg_valence[df$is_rainy == 0])   # average valence on dry days

aggregate(avg_valence ~ city + is_rainy, data = df, FUN = mean)

boxplot(avg_valence ~ is_rainy, data = df,
        names = c("Dry", "Rainy"),
        main = "Valence on dry vs rainy days",
        ylab = "Average valence")

w <- aggregate(avg_valence ~ city + is_weekend, data = df, FUN = mean)
w

weekday <- w[w$is_weekend == 0, ]
weekend <- w[w$is_weekend == 1, ]
diff <- weekend$avg_valence - weekday$avg_valence

barplot(diff,
        names.arg = weekday$city,
        main = "Weekend minus weekday valence",
        ylab = "Difference in valence",
        las = 2)


london <- df[df$city == "London", ]

plot(london$temp_mean, london$avg_energy,
     main = "London: temperature vs song energy",
     xlab = "Temperature (C)",
     ylab = "Average energy")


# Save the boxplot
png("rain_boxplot.png", width = 700, height = 500)
boxplot(avg_valence ~ is_rainy, data = df,
        names = c("Dry", "Rainy"),
        main = "Valence on dry vs rainy days",
        ylab = "Average valence")
dev.off()

# Save the weekend bar chart
png("weekend_barplot.png", width = 700, height = 500)
barplot(diff,
        names.arg = weekday$city,
        main = "Weekend minus weekday valence",
        ylab = "Difference in valence",
        las = 2)
dev.off()

# Save the weekday/weekend table
write.csv(w, "weekend_summary.csv", row.names = FALSE)

getwd()

# Model 1: rain only (the naive version)
m1 <- lm(avg_valence ~ is_rainy, data = df)
summary(m1)

# Model 2: rain, but controlling for the other things
m2 <- lm(avg_valence ~ is_rainy + temp_mean + is_weekend + factor(month) + factor(city), data = df)
summary(m2)
