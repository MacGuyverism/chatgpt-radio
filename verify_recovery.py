import json
import os
from uuid import UUID

from radio_production import http
from radio_station_worker import StationService, process


class InterruptedWorker(StationService):
    def rpc(self, name, **args):
        if name == "claim_station_edition":
            job_id = UUID(os.environ["RECOVERY_JOB_ID"])
            url = self.origin + f"/rest/v1/briefsona_jobs?id=eq.{job_id}&select=*"
            job, = json.loads(http(url, headers=self.headers))
            if job["request_key"] != "phase4-recovery-test" or job["state"] != "running":
                raise RuntimeError("The dedicated recovery fixture is not ready")
            return [job]
        result = super().rpc(name, **args)
        if name == "finish_station_provider_call":
            os._exit(75)
        return result


if __name__ == "__main__":
    process(InterruptedWorker())
