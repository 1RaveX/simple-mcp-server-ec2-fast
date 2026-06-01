from config import load_policies


class PolicyValidationError(Exception):
    pass


class PolicyValidator:
    def __init__(self, policies=None):
        self.policies = policies if policies is not None else load_policies()

    def get_policy(self, service: str, operation: str):
        return self.policies.get(service, {}).get(operation)

    def assert_action_allowed(self, service: str, operation: str):
        policy = self.get_policy(service, operation)
        if not policy:
            raise PolicyValidationError(
                f"No hay una policy definida para {service}.{operation}."
            )
        if "Action" not in policy:
            raise PolicyValidationError(
                f"La policy de {service}.{operation} no define la clave 'Action'."
            )
        return policy

    def allowed_actions(self, service: str, operation: str):
        policy = self.assert_action_allowed(service, operation)
        actions = policy["Action"]
        if isinstance(actions, str):
            return [actions]
        return list(actions)
