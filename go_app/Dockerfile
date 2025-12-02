FROM golang:1.25.4-alpine

WORKDIR /app

COPY go.mod go.sum ./
RUN go mod download

COPY . .

RUN go build -o /hcml

EXPOSE 7946

CMD [ "/hcml" ]