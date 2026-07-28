import sys


def clients_to_set(clients):
    return set(clients)


def participants_to_set(participants):
    return set(participants)


def recipients_to_set(recipients):
    return set(recipients)


def marketing():
    clients = [
        'andrew@gmail.com', 'jessica@gmail.com', 'ted@mosby.com',
        'john@snow.is', 'bill_gates@live.com', 'mark@facebook.com',
        'elon@paypal.com', 'jessica@gmail.com'
    ]
    participants = [
        'walter@heisenberg.com', 'vasily@mail.ru',
        'pinkman@yo.org', 'jessica@gmail.com', 'elon@paypal.com',
        'pinkman@yo.org', 'mr@robot.gov', 'eleven@yahoo.com'
    ]
    recipients = [
        'andrew@gmail.com', 'jessica@gmail.com', 'john@snow.is'
    ]
    clients_set = clients_to_set(clients)
    participants_set = participants_to_set(participants)
    recipients_set = recipients_to_set(recipients)
    args = sys.argv
    if len(args) != 2:
        return
    task = args[1]
    if task == 'call_center':
        result = clients_set - recipients_set
        print('\n'.join(sorted(result)))
    elif task == 'potential_clients':
        result = participants_set - clients_set
        print('\n'.join(sorted(result)))
    elif task == 'loyalty_program':
        result = clients_set - participants_set
        print('\n'.join(sorted(result)))
    else:
        raise Exception('Unknown task')


if __name__ == '__main__':
    marketing()
