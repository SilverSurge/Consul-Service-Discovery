package main

import (
	"fmt"
	"log"
	"os"
	"time"

	consulapi "github.com/hashicorp/consul/api"
)

const (
	CONSUL_HOST         = "consul-server"
	CONSUL_PORT         = "8500"
	PYTHON_SERVICE_NAME = "python-fastapi" // the name we registered the python app with
)

func main() {
	config := consulapi.DefaultConfig()
	config.Address = fmt.Sprintf("%s:%s", CONSUL_HOST, CONSUL_PORT)

	consulClient, err := consulapi.NewClient(config)
	if err != nil {
		log.Fatalf("error creating consul client: %v", err)
	}

	ticker := time.NewTicker(1 * time.Second)
	defer ticker.Stop()

	hostname := os.Getenv("HOSTNAME")
	if hostname == "" {
		hostname = "go-app-unknown"
	}

	fmt.Printf("[%s] starting go application to monitor python services via consul\n", hostname)

	for range ticker.C {
		// query consul for healthy services
		services, _, err := consulClient.Health().Service(PYTHON_SERVICE_NAME, "", true, nil)
		if err != nil {
			log.Printf("[%s] error querying consul for services: %v", hostname, err)
			continue
		}

		fmt.Printf("[%s] discovered python services at %s:\n", hostname, time.Now().Format("15:04:05"))
		if len(services) == 0 {
			fmt.Printf("  NO healthy '%s' services found\n", PYTHON_SERVICE_NAME)
		} else {
			for _, service := range services {
				fmt.Printf("  - service_id: %s, address: %s:%d\n", service.Service.ID, service.Service.Address, service.Service.Port)
			}
		}
	}
}
