FROM mcr.microsoft.com/dotnet/sdk:8.0@sha256:4cdea2a99ba7f4d8a48ebe250ec01db119d2102c141f85411a576be7bac5eb23
WORKDIR /app
COPY . .
RUN dotnet build -c Release -o out
CMD ["dotnet", "out/App.dll"]
