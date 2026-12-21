# Обычная (single-stage) сборка: Maven, JDK, исходники и зависимости остаются в образе
FROM maven:3.8.5-openjdk-17-slim

WORKDIR /app

COPY pom.xml ./
COPY src ./src

RUN mvn clean package -DskipTests

# Копируем собранный jar-файл в рабочий каталог
RUN cp /app/target/*.jar app.jar

EXPOSE 8080

ENTRYPOINT ["java", "-jar", "app.jar"]
