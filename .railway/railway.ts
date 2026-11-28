import { defineRailway, github, project, service, volume } from "railway/iac";

// Variables stay on Railway; this file never reads or writes secrets.
export const partial = "SilverBullet";
export default defineRailway(() => {
  const data = volume("silverbullet-volume", {
    region: "europe-west4-drams3a",
    sizeMB: 5000,
    allowOnlineResize: true,
  });
  const SilverBullet = service("SilverBullet", {
    source: github("robinber/silverbullet-railway", { branch: "main", checkSuites: false }),
    build: { buildEnvironment: "V3", builder: "DOCKERFILE", dockerfilePath: "Dockerfile" },
    healthcheck: "/.instance",
    healthcheckTimeout: 120,
    replicas: { "europe-west4-drams3a": 1 },
    deploy: {
      sleepApplication: false,
      restartPolicyType: "ON_FAILURE",
      restartPolicyMaxRetries: 5,
      requiredMountPath: "/data",
    },
    volumeMounts: { "/data": data },
    networking: { privateNetworkEndpoint: "silverbullet" },
  });

  return project("SilverBullet", {
    variables: { managed: false },
    resources: [SilverBullet, data],
  });
});
