# Этап 1: сборка приложения Maven в образе с JDK
FROM maven:3.8.5-openjdk-17-slim AS build

WORKDIR /app

COPY pom.xml ./
COPY src ./src

RUN mvn clean package -DskipTests

# Этап 2: минимальный runtime-образ только с JRE и готовым jar-файлом
FROM eclipse-temurin:17.0.14_7-jre-jammy

WORKDIR /app

COPY --from=build /app/target/*.jar app.jar

EXPOSE 8080

ENTRYPOINT ["java", "-jar", "app.jar"]
