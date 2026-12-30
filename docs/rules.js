const hints = {
  "bt.Axon": [
    "BTV11-001",
    "Axon removed",
    "Host an HTTP service. For HTTP use bt.http_auth.sign and bt.http_auth.verify. Advertise the service with bt.ServeAxon.",
    {
      "expected": "bt.ServeAxon",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.ServeAxon",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "bt.Dendrite": [
    "BTV11-002",
    "Dendrite removed",
    "Use an HTTP client. For HTTP use bt.http_auth.sign and bt.http_auth.verify. Advertise the service with bt.ServeAxon.",
    {
      "expected": "bt.ServeAxon",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.ServeAxon",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "bt.Synapse": [
    "BTV11-003",
    "Synapse removed",
    "Define request and response schemas. For HTTP use bt.http_auth.sign and bt.http_auth.verify. Advertise the service with bt.ServeAxon.",
    {
      "expected": "bt.ServeAxon",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.ServeAxon",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "bt.StreamingSynapse": [
    "BTV11-004",
    "StreamingSynapse removed",
    "Stream via SSE or WebSockets. For HTTP use bt.http_auth.sign and bt.http_auth.verify. Advertise the service with bt.ServeAxon.",
    {
      "expected": "bt.ServeAxon",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.ServeAxon",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "bt.SubnetsAPI": [
    "BTV11-005",
    "SubnetsAPI removed",
    "Own the HTTP endpoints. For HTTP use bt.http_auth.sign and bt.http_auth.verify. Advertise the service with bt.ServeAxon.",
    {
      "expected": "bt.ServeAxon",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.ServeAxon",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "bt.Tensor": [
    "BTV11-006",
    "Tensor removed",
    "Use framework serialization. For HTTP use bt.http_auth.sign and bt.http_auth.verify. Advertise the service with bt.ServeAxon.",
    {
      "expected": "bt.ServeAxon",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.ServeAxon",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "bt.AsyncSubtensor": [
    "BTV11-007",
    "Separate async client removed",
    "async with bt.Subtensor() as client: ...",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.Subtensor",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "bt.get_async_subtensor": [
    "BTV11-007",
    "Separate async client removed",
    "async with bt.Subtensor() as client: ...",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.Subtensor",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "bt.MockSubtensor": [
    "BTV11-008",
    "Mock backend removed",
    "Use a Docker localnet or simnet for integration tests.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "bt.weight_utils": [
    "BTV11-009",
    "Legacy weight preprocessing removed",
    "Pass float weights directly to bt.SetWeights.",
    {
      "expected": "bt.SetWeights",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.SetWeights",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "bt.Config": [
    "BTV11-010",
    "SDK argument parsing removed",
    "Own argparse in the application and pass explicit constructor arguments.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "bt.config": [
    "BTV11-010",
    "SDK argument parsing removed",
    "Own argparse in the application and pass explicit constructor arguments.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "bt.add_args": [
    "BTV11-010",
    "SDK argument parsing removed",
    "Own argparse in the application and pass explicit constructor arguments.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "bt.logging": [
    "BTV11-011",
    "SDK logger removed",
    "Import logging and use logging.getLogger(__name__). Review custom levels and handlers.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "bt.Metagraph": [
    "BTV11-012",
    "Metagraph is a snapshot",
    "sub.subnets.metagraph(netuid)",
    {
      "status": "name-only",
      "read": "metagraph",
      "expected": "sub.subnets.metagraph",
      "catalog": "",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.metagraph",
        "status": "verified",
        "parameters": {
          "block": false,
          "commitments": false,
          "netuid": true,
          "revealed_encoding": false
        }
      }
    }
  ],
  "bt.ExtrinsicResponse": [
    "BTV11-013",
    "Transaction result changed",
    "Use ExtrinsicResult and inspect result.error.code and result.error.remediation on failure.",
    {
      "status": "reference",
      "error_codes": 18,
      "chain_errors": 513,
      "sdk": {
        "version": "11.3.18",
        "path": "bittensor.result.ExtrinsicResult",
        "status": "verified",
        "parameters": null
      }
    }
  ],
  "bt.Keypair": [
    "BTV11-015",
    "No top-level Keypair export",
    "Obtain the appropriate keypair from bittensor.wallet.Wallet.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "bittensor.wallet.Wallet",
        "status": "verified",
        "parameters": {
          "hotkey": false,
          "name": false,
          "path": false
        }
      }
    }
  ],
  "bt.Keyfile": [
    "BTV11-015",
    "No top-level Keyfile export",
    "Use bittensor.keyfiles.Keyfile. Keypairs come from the wallet.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "bittensor.keyfiles.Keyfile",
        "status": "verified",
        "parameters": {
          "name": false,
          "path": true,
          "should_save_to_env": false
        }
      }
    }
  ],
  "bt.BalanceUnitMismatchError": [
    "BTV11-023",
    "Balance API changed",
    "Use bt.UnitMismatchError.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "bt.BalanceTypeError": [
    "BTV11-023",
    "Balance API changed",
    "Use TypeError.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "mg.S": [
    "BTV11-012",
    "Metagraph is a snapshot",
    "[n.total_stake for n in mg]",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "bittensor.metagraph.MetagraphNeuron.total_stake",
        "status": "verified",
        "parameters": null
      }
    }
  ],
  "mg.I": [
    "BTV11-012",
    "Metagraph is a snapshot",
    "[n.incentive for n in mg]",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "bittensor.metagraph.MetagraphNeuron.incentive",
        "status": "verified",
        "parameters": null
      }
    }
  ],
  "mg.D": [
    "BTV11-012",
    "Metagraph is a snapshot",
    "[n.dividends for n in mg]",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "bittensor.metagraph.MetagraphNeuron.dividends",
        "status": "verified",
        "parameters": null
      }
    }
  ],
  "mg.C": [
    "BTV11-012",
    "Metagraph is a snapshot",
    "[n.consensus for n in mg]",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "bittensor.metagraph.MetagraphNeuron.consensus",
        "status": "verified",
        "parameters": null
      }
    }
  ],
  "mg.axons": [
    "BTV11-012",
    "Metagraph is a snapshot",
    "[n.axon for n in mg]",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "bittensor.metagraph.MetagraphNeuron.axon",
        "status": "verified",
        "parameters": null
      }
    }
  ],
  "mg.W": [
    "BTV11-012",
    "Metagraph is a snapshot",
    "sub.weights.weights(netuid=...)",
    {
      "status": "verified",
      "read": "weights",
      "expected": "sub.weights.weights",
      "catalog": "sub.weights.weights",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.weights.weights",
        "status": "verified",
        "parameters": {
          "block": false,
          "mechid": false,
          "netuid": true
        }
      }
    }
  ],
  "mg.B": [
    "BTV11-012",
    "Metagraph is a snapshot",
    "sub.weights.bonds(netuid=...)",
    {
      "status": "verified",
      "read": "bonds",
      "expected": "sub.weights.bonds",
      "catalog": "sub.weights.bonds",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.weights.bonds",
        "status": "verified",
        "parameters": {
          "block": false,
          "mechid": false,
          "netuid": true
        }
      }
    }
  ],
  "mg.sync": [
    "BTV11-012",
    "Metagraph is a snapshot",
    "sub.subnets.metagraph(netuid, block=...)",
    {
      "status": "name-only",
      "read": "metagraph",
      "expected": "sub.subnets.metagraph",
      "catalog": "",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.metagraph",
        "status": "verified",
        "parameters": {
          "block": false,
          "commitments": false,
          "netuid": true,
          "revealed_encoding": false
        }
      }
    }
  ],
  "mg.save": [
    "BTV11-012",
    "Metagraph is a snapshot",
    "Persist mg.raw explicitly.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "mg.load": [
    "BTV11-012",
    "Metagraph is a snapshot",
    "Read your own persisted mg.raw snapshot.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "mg.Metagraph": [
    "BTV11-012",
    "Metagraph is a snapshot",
    "sub.subnets.metagraph(netuid)",
    {
      "status": "name-only",
      "read": "metagraph",
      "expected": "sub.subnets.metagraph",
      "catalog": "",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.metagraph",
        "status": "verified",
        "parameters": {
          "block": false,
          "commitments": false,
          "netuid": true,
          "revealed_encoding": false
        }
      }
    }
  ],
  "sub.get_balance": [
    "BTV11-014",
    "Flat client API removed",
    "sub.balances.get(...)",
    {
      "status": "review",
      "read": "balance",
      "expected": "sub.balances.get",
      "catalog": "sub.balances.balance",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.balances.get",
        "status": "verified",
        "parameters": {
          "address": true,
          "block": false
        }
      }
    }
  ],
  "sub.get_balances": [
    "BTV11-014",
    "Flat client API removed",
    "sub.balances.get_many(...)",
    {
      "status": "review",
      "read": "balances",
      "expected": "sub.balances.get_many",
      "catalog": "sub.balances.balances",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.balances.get_many",
        "status": "verified",
        "parameters": {
          "addresses": true,
          "block": false
        }
      }
    }
  ],
  "sub.get_stake": [
    "BTV11-014",
    "Flat client API removed",
    "sub.staking.get(...)",
    {
      "status": "review",
      "read": "stake",
      "expected": "sub.staking.get",
      "catalog": "sub.staking.stake",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.staking.get",
        "status": "verified",
        "parameters": {
          "block": false,
          "coldkey_ss58": true,
          "hotkey_ss58": true,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_stake_for_coldkey": [
    "BTV11-014",
    "Flat client API removed",
    "sub.staking.stake_for_coldkey(...)",
    {
      "status": "verified",
      "read": "stake_for_coldkey",
      "expected": "sub.staking.stake_for_coldkey",
      "catalog": "sub.staking.stake_for_coldkey",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.staking.stake_for_coldkey",
        "status": "verified",
        "parameters": {
          "block": false,
          "coldkey_ss58": true
        }
      }
    }
  ],
  "sub.all_subnets": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.all(...)",
    {
      "status": "review",
      "read": "subnets",
      "expected": "sub.subnets.all",
      "catalog": "sub.subnets.subnets",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.all",
        "status": "verified",
        "parameters": {
          "block": false
        }
      }
    }
  ],
  "sub.get_subnets": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.all(...)",
    {
      "status": "review",
      "read": "subnets",
      "expected": "sub.subnets.all",
      "catalog": "sub.subnets.subnets",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.all",
        "status": "verified",
        "parameters": {
          "block": false
        }
      }
    }
  ],
  "sub.get_all_subnets_info": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.all(...)",
    {
      "status": "review",
      "read": "subnets",
      "expected": "sub.subnets.all",
      "catalog": "sub.subnets.subnets",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.all",
        "status": "verified",
        "parameters": {
          "block": false
        }
      }
    }
  ],
  "sub.get_all_subnets_netuid": [
    "BTV11-014",
    "Flat client API removed",
    "[item.netuid for item in sub.subnets.all()]",
    {
      "status": "review",
      "read": "subnets",
      "expected": "sub.subnets.all",
      "catalog": "sub.subnets.subnets",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.all",
        "status": "verified",
        "parameters": {
          "block": false
        }
      }
    }
  ],
  "sub.get_total_subnets": [
    "BTV11-014",
    "Flat client API removed",
    "len(sub.subnets.all())",
    {
      "status": "review",
      "read": "subnets",
      "expected": "sub.subnets.all",
      "catalog": "sub.subnets.subnets",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.all",
        "status": "verified",
        "parameters": {
          "block": false
        }
      }
    }
  ],
  "sub.subnet": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.info(...)",
    {
      "status": "review",
      "read": "subnet",
      "expected": "sub.subnets.info",
      "catalog": "sub.subnets.subnet",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.info",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_subnet_info": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.info(...)",
    {
      "status": "review",
      "read": "subnet",
      "expected": "sub.subnets.info",
      "catalog": "sub.subnets.subnet",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.info",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.metagraph": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.metagraph(...)",
    {
      "status": "name-only",
      "read": "metagraph",
      "expected": "sub.subnets.metagraph",
      "catalog": "",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.metagraph",
        "status": "verified",
        "parameters": {
          "block": false,
          "commitments": false,
          "netuid": true,
          "revealed_encoding": false
        }
      }
    }
  ],
  "sub.get_metagraph": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.metagraph(...)",
    {
      "status": "name-only",
      "read": "metagraph",
      "expected": "sub.subnets.metagraph",
      "catalog": "",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.metagraph",
        "status": "verified",
        "parameters": {
          "block": false,
          "commitments": false,
          "netuid": true,
          "revealed_encoding": false
        }
      }
    }
  ],
  "sub.neurons": [
    "BTV11-014",
    "Flat client API removed",
    "sub.neurons.all(netuid, lite=False)",
    {
      "status": "review",
      "read": "neurons",
      "expected": "sub.neurons.all",
      "catalog": "sub.neurons.neurons",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.neurons.all",
        "status": "verified",
        "parameters": {
          "block": false,
          "lite": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.neurons_lite": [
    "BTV11-014",
    "Flat client API removed",
    "sub.neurons.all(netuid, lite=True)",
    {
      "status": "review",
      "read": "neurons",
      "expected": "sub.neurons.all",
      "catalog": "sub.neurons.neurons",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.neurons.all",
        "status": "verified",
        "parameters": {
          "block": false,
          "lite": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_uid_for_hotkey_on_subnet": [
    "BTV11-014",
    "Flat client API removed",
    "sub.neurons.uid(...)",
    {
      "status": "verified",
      "read": "uid",
      "expected": "sub.neurons.uid",
      "catalog": "sub.neurons.uid",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.neurons.uid",
        "status": "verified",
        "parameters": {
          "block": false,
          "hotkey_ss58": true,
          "netuid": true
        }
      }
    }
  ],
  "sub.is_hotkey_registered": [
    "BTV11-014",
    "Flat client API removed",
    "sub.neurons.uid(...)",
    {
      "status": "verified",
      "read": "uid",
      "expected": "sub.neurons.uid",
      "catalog": "sub.neurons.uid",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.neurons.uid",
        "status": "verified",
        "parameters": {
          "block": false,
          "hotkey_ss58": true,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_subnet_price": [
    "BTV11-014",
    "Flat client API removed",
    "sub.prices.alpha_price(...)",
    {
      "status": "verified",
      "read": "alpha_price",
      "expected": "sub.prices.alpha_price",
      "catalog": "sub.prices.alpha_price",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.prices.alpha_price",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_subnet_prices": [
    "BTV11-014",
    "Flat client API removed",
    "sub.prices.alpha_prices(...)",
    {
      "status": "verified",
      "read": "alpha_prices",
      "expected": "sub.prices.alpha_prices",
      "catalog": "sub.prices.alpha_prices",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.prices.alpha_prices",
        "status": "verified",
        "parameters": {
          "block": false
        }
      }
    }
  ],
  "sub.get_block_hash": [
    "BTV11-014",
    "Flat client API removed",
    "sub.block_info(...)",
    {
      "status": "review",
      "read": "block_info",
      "expected": "sub.block_info",
      "catalog": "sub.chain.block_info",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.Client.block_info",
        "status": "verified",
        "parameters": {
          "block": false
        }
      }
    }
  ],
  "sub.get_block_info": [
    "BTV11-014",
    "Flat client API removed",
    "sub.block_info(...)",
    {
      "status": "review",
      "read": "block_info",
      "expected": "sub.block_info",
      "catalog": "sub.chain.block_info",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.Client.block_info",
        "status": "verified",
        "parameters": {
          "block": false
        }
      }
    }
  ],
  "sub.get_timestamp": [
    "BTV11-014",
    "Flat client API removed",
    "sub.timestamp(...)",
    {
      "status": "review",
      "read": "timestamp",
      "expected": "sub.timestamp",
      "catalog": "sub.chain.timestamp",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.Client.timestamp",
        "status": "verified",
        "parameters": {
          "block": false
        }
      }
    }
  ],
  "sub.get_current_block": [
    "BTV11-014",
    "Flat client API removed",
    "sub.block",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.Client.block",
        "status": "verified",
        "parameters": {}
      }
    }
  ],
  "sub.subnet_hyperparameters": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.subnet_hyperparameters(...)",
    {
      "status": "verified",
      "read": "subnet_hyperparameters",
      "expected": "sub.subnets.subnet_hyperparameters",
      "catalog": "sub.subnets.subnet_hyperparameters",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.subnet_hyperparameters",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_subnet_hyperparameters": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.subnet_hyperparameters(...)",
    {
      "status": "verified",
      "read": "subnet_hyperparameters",
      "expected": "sub.subnets.subnet_hyperparameters",
      "catalog": "sub.subnets.subnet_hyperparameters",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.subnet_hyperparameters",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.subnet_registration_cost": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.subnet_registration_cost(...)",
    {
      "status": "verified",
      "read": "subnet_registration_cost",
      "expected": "sub.subnets.subnet_registration_cost",
      "catalog": "sub.subnets.subnet_registration_cost",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.subnet_registration_cost",
        "status": "verified",
        "parameters": {
          "block": false
        }
      }
    }
  ],
  "sub.get_subnet_registration_cost": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.subnet_registration_cost(...)",
    {
      "status": "verified",
      "read": "subnet_registration_cost",
      "expected": "sub.subnets.subnet_registration_cost",
      "catalog": "sub.subnets.subnet_registration_cost",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.subnet_registration_cost",
        "status": "verified",
        "parameters": {
          "block": false
        }
      }
    }
  ],
  "sub.mechanism_count": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.mechanism_count(...)",
    {
      "status": "verified",
      "read": "mechanism_count",
      "expected": "sub.subnets.mechanism_count",
      "catalog": "sub.subnets.mechanism_count",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.mechanism_count",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_mechanism_count": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.mechanism_count(...)",
    {
      "status": "verified",
      "read": "mechanism_count",
      "expected": "sub.subnets.mechanism_count",
      "catalog": "sub.subnets.mechanism_count",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.mechanism_count",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.mechanism_emission_split": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.mechanism_emission_split(...)",
    {
      "status": "verified",
      "read": "mechanism_emission_split",
      "expected": "sub.subnets.mechanism_emission_split",
      "catalog": "sub.subnets.mechanism_emission_split",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.mechanism_emission_split",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_mechanism_emission_split": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.mechanism_emission_split(...)",
    {
      "status": "verified",
      "read": "mechanism_emission_split",
      "expected": "sub.subnets.mechanism_emission_split",
      "catalog": "sub.subnets.mechanism_emission_split",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.mechanism_emission_split",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.commit_reveal_enabled": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.commit_reveal_enabled(...)",
    {
      "status": "verified",
      "read": "commit_reveal_enabled",
      "expected": "sub.subnets.commit_reveal_enabled",
      "catalog": "sub.subnets.commit_reveal_enabled",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.commit_reveal_enabled",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_commit_reveal_enabled": [
    "BTV11-014",
    "Flat client API removed",
    "sub.subnets.commit_reveal_enabled(...)",
    {
      "status": "verified",
      "read": "commit_reveal_enabled",
      "expected": "sub.subnets.commit_reveal_enabled",
      "catalog": "sub.subnets.commit_reveal_enabled",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.subnets.commit_reveal_enabled",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.netuids_for_hotkey": [
    "BTV11-014",
    "Flat client API removed",
    "sub.neurons.netuids_for_hotkey(...)",
    {
      "status": "verified",
      "read": "netuids_for_hotkey",
      "expected": "sub.neurons.netuids_for_hotkey",
      "catalog": "sub.neurons.netuids_for_hotkey",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.neurons.netuids_for_hotkey",
        "status": "verified",
        "parameters": {
          "block": false,
          "hotkey_ss58": true
        }
      }
    }
  ],
  "sub.get_netuids_for_hotkey": [
    "BTV11-014",
    "Flat client API removed",
    "sub.neurons.netuids_for_hotkey(...)",
    {
      "status": "verified",
      "read": "netuids_for_hotkey",
      "expected": "sub.neurons.netuids_for_hotkey",
      "catalog": "sub.neurons.netuids_for_hotkey",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.neurons.netuids_for_hotkey",
        "status": "verified",
        "parameters": {
          "block": false,
          "hotkey_ss58": true
        }
      }
    }
  ],
  "sub.hotkey_owner": [
    "BTV11-014",
    "Flat client API removed",
    "sub.neurons.hotkey_owner(...)",
    {
      "status": "verified",
      "read": "hotkey_owner",
      "expected": "sub.neurons.hotkey_owner",
      "catalog": "sub.neurons.hotkey_owner",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.neurons.hotkey_owner",
        "status": "verified",
        "parameters": {
          "block": false,
          "hotkey_ss58": true
        }
      }
    }
  ],
  "sub.get_hotkey_owner": [
    "BTV11-014",
    "Flat client API removed",
    "sub.neurons.hotkey_owner(...)",
    {
      "status": "verified",
      "read": "hotkey_owner",
      "expected": "sub.neurons.hotkey_owner",
      "catalog": "sub.neurons.hotkey_owner",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.neurons.hotkey_owner",
        "status": "verified",
        "parameters": {
          "block": false,
          "hotkey_ss58": true
        }
      }
    }
  ],
  "sub.owned_hotkeys": [
    "BTV11-014",
    "Flat client API removed",
    "sub.neurons.owned_hotkeys(...)",
    {
      "status": "verified",
      "read": "owned_hotkeys",
      "expected": "sub.neurons.owned_hotkeys",
      "catalog": "sub.neurons.owned_hotkeys",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.neurons.owned_hotkeys",
        "status": "verified",
        "parameters": {
          "block": false,
          "coldkey_ss58": true
        }
      }
    }
  ],
  "sub.get_owned_hotkeys": [
    "BTV11-014",
    "Flat client API removed",
    "sub.neurons.owned_hotkeys(...)",
    {
      "status": "verified",
      "read": "owned_hotkeys",
      "expected": "sub.neurons.owned_hotkeys",
      "catalog": "sub.neurons.owned_hotkeys",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.neurons.owned_hotkeys",
        "status": "verified",
        "parameters": {
          "block": false,
          "coldkey_ss58": true
        }
      }
    }
  ],
  "sub.delegates": [
    "BTV11-014",
    "Flat client API removed",
    "sub.delegation.delegates(...)",
    {
      "status": "verified",
      "read": "delegates",
      "expected": "sub.delegation.delegates",
      "catalog": "sub.delegation.delegates",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.delegation.delegates",
        "status": "verified",
        "parameters": {
          "block": false
        }
      }
    }
  ],
  "sub.get_delegates": [
    "BTV11-014",
    "Flat client API removed",
    "sub.delegation.delegates(...)",
    {
      "status": "verified",
      "read": "delegates",
      "expected": "sub.delegation.delegates",
      "catalog": "sub.delegation.delegates",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.delegation.delegates",
        "status": "verified",
        "parameters": {
          "block": false
        }
      }
    }
  ],
  "sub.delegated": [
    "BTV11-014",
    "Flat client API removed",
    "sub.delegation.delegated(...)",
    {
      "status": "verified",
      "read": "delegated",
      "expected": "sub.delegation.delegated",
      "catalog": "sub.delegation.delegated",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.delegation.delegated",
        "status": "verified",
        "parameters": {
          "block": false,
          "coldkey_ss58": true
        }
      }
    }
  ],
  "sub.get_delegated": [
    "BTV11-014",
    "Flat client API removed",
    "sub.delegation.delegated(...)",
    {
      "status": "verified",
      "read": "delegated",
      "expected": "sub.delegation.delegated",
      "catalog": "sub.delegation.delegated",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.delegation.delegated",
        "status": "verified",
        "parameters": {
          "block": false,
          "coldkey_ss58": true
        }
      }
    }
  ],
  "sub.delegate_take": [
    "BTV11-014",
    "Flat client API removed",
    "sub.delegation.delegate_take(...)",
    {
      "status": "verified",
      "read": "delegate_take",
      "expected": "sub.delegation.delegate_take",
      "catalog": "sub.delegation.delegate_take",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.delegation.delegate_take",
        "status": "verified",
        "parameters": {
          "block": false,
          "hotkey_ss58": true
        }
      }
    }
  ],
  "sub.get_delegate_take": [
    "BTV11-014",
    "Flat client API removed",
    "sub.delegation.delegate_take(...)",
    {
      "status": "verified",
      "read": "delegate_take",
      "expected": "sub.delegation.delegate_take",
      "catalog": "sub.delegation.delegate_take",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.delegation.delegate_take",
        "status": "verified",
        "parameters": {
          "block": false,
          "hotkey_ss58": true
        }
      }
    }
  ],
  "sub.children": [
    "BTV11-014",
    "Flat client API removed",
    "sub.delegation.children(...)",
    {
      "status": "verified",
      "read": "children",
      "expected": "sub.delegation.children",
      "catalog": "sub.delegation.children",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.delegation.children",
        "status": "verified",
        "parameters": {
          "block": false,
          "hotkey_ss58": true,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_children": [
    "BTV11-014",
    "Flat client API removed",
    "sub.delegation.children(...)",
    {
      "status": "verified",
      "read": "children",
      "expected": "sub.delegation.children",
      "catalog": "sub.delegation.children",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.delegation.children",
        "status": "verified",
        "parameters": {
          "block": false,
          "hotkey_ss58": true,
          "netuid": true
        }
      }
    }
  ],
  "sub.parents": [
    "BTV11-014",
    "Flat client API removed",
    "sub.delegation.parents(...)",
    {
      "status": "verified",
      "read": "parents",
      "expected": "sub.delegation.parents",
      "catalog": "sub.delegation.parents",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.delegation.parents",
        "status": "verified",
        "parameters": {
          "block": false,
          "hotkey_ss58": true,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_parents": [
    "BTV11-014",
    "Flat client API removed",
    "sub.delegation.parents(...)",
    {
      "status": "verified",
      "read": "parents",
      "expected": "sub.delegation.parents",
      "catalog": "sub.delegation.parents",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.delegation.parents",
        "status": "verified",
        "parameters": {
          "block": false,
          "hotkey_ss58": true,
          "netuid": true
        }
      }
    }
  ],
  "sub.commitment": [
    "BTV11-014",
    "Flat client API removed",
    "sub.identity.commitment(...)",
    {
      "status": "verified",
      "read": "commitment",
      "expected": "sub.identity.commitment",
      "catalog": "sub.identity.commitment",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.identity.commitment",
        "status": "verified",
        "parameters": {
          "block": false,
          "hotkey_ss58": true,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_commitment": [
    "BTV11-014",
    "Flat client API removed",
    "sub.identity.commitment(...)",
    {
      "status": "verified",
      "read": "commitment",
      "expected": "sub.identity.commitment",
      "catalog": "sub.identity.commitment",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.identity.commitment",
        "status": "verified",
        "parameters": {
          "block": false,
          "hotkey_ss58": true,
          "netuid": true
        }
      }
    }
  ],
  "sub.weights": [
    "BTV11-014",
    "Flat client API removed",
    "sub.weights.weights(...)",
    {
      "status": "verified",
      "read": "weights",
      "expected": "sub.weights.weights",
      "catalog": "sub.weights.weights",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.weights.weights",
        "status": "verified",
        "parameters": {
          "block": false,
          "mechid": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_weights": [
    "BTV11-014",
    "Flat client API removed",
    "sub.weights.weights(...)",
    {
      "status": "verified",
      "read": "weights",
      "expected": "sub.weights.weights",
      "catalog": "sub.weights.weights",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.weights.weights",
        "status": "verified",
        "parameters": {
          "block": false,
          "mechid": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.bonds": [
    "BTV11-014",
    "Flat client API removed",
    "sub.weights.bonds(...)",
    {
      "status": "verified",
      "read": "bonds",
      "expected": "sub.weights.bonds",
      "catalog": "sub.weights.bonds",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.weights.bonds",
        "status": "verified",
        "parameters": {
          "block": false,
          "mechid": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_bonds": [
    "BTV11-014",
    "Flat client API removed",
    "sub.weights.bonds(...)",
    {
      "status": "verified",
      "read": "bonds",
      "expected": "sub.weights.bonds",
      "catalog": "sub.weights.bonds",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.weights.bonds",
        "status": "verified",
        "parameters": {
          "block": false,
          "mechid": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.timelocked_weight_commits": [
    "BTV11-014",
    "Flat client API removed",
    "sub.weights.timelocked_weight_commits(...)",
    {
      "status": "verified",
      "read": "timelocked_weight_commits",
      "expected": "sub.weights.timelocked_weight_commits",
      "catalog": "sub.weights.timelocked_weight_commits",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.weights.timelocked_weight_commits",
        "status": "verified",
        "parameters": {
          "block": false,
          "mechid": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_timelocked_weight_commits": [
    "BTV11-014",
    "Flat client API removed",
    "sub.weights.timelocked_weight_commits(...)",
    {
      "status": "verified",
      "read": "timelocked_weight_commits",
      "expected": "sub.weights.timelocked_weight_commits",
      "catalog": "sub.weights.timelocked_weight_commits",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.weights.timelocked_weight_commits",
        "status": "verified",
        "parameters": {
          "block": false,
          "mechid": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.difficulty": [
    "BTV11-014",
    "Flat client API removed",
    "sub.hyperparameters.difficulty(...)",
    {
      "status": "verified",
      "read": "difficulty",
      "expected": "sub.hyperparameters.difficulty",
      "catalog": "sub.hyperparameters.difficulty",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.hyperparameters.difficulty",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_difficulty": [
    "BTV11-014",
    "Flat client API removed",
    "sub.hyperparameters.difficulty(...)",
    {
      "status": "verified",
      "read": "difficulty",
      "expected": "sub.hyperparameters.difficulty",
      "catalog": "sub.hyperparameters.difficulty",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.hyperparameters.difficulty",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.immunity_period": [
    "BTV11-014",
    "Flat client API removed",
    "sub.hyperparameters.immunity_period(...)",
    {
      "status": "verified",
      "read": "immunity_period",
      "expected": "sub.hyperparameters.immunity_period",
      "catalog": "sub.hyperparameters.immunity_period",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.hyperparameters.immunity_period",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_immunity_period": [
    "BTV11-014",
    "Flat client API removed",
    "sub.hyperparameters.immunity_period(...)",
    {
      "status": "verified",
      "read": "immunity_period",
      "expected": "sub.hyperparameters.immunity_period",
      "catalog": "sub.hyperparameters.immunity_period",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.hyperparameters.immunity_period",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.min_allowed_weights": [
    "BTV11-014",
    "Flat client API removed",
    "sub.hyperparameters.min_allowed_weights(...)",
    {
      "status": "verified",
      "read": "min_allowed_weights",
      "expected": "sub.hyperparameters.min_allowed_weights",
      "catalog": "sub.hyperparameters.min_allowed_weights",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.hyperparameters.min_allowed_weights",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_min_allowed_weights": [
    "BTV11-014",
    "Flat client API removed",
    "sub.hyperparameters.min_allowed_weights(...)",
    {
      "status": "verified",
      "read": "min_allowed_weights",
      "expected": "sub.hyperparameters.min_allowed_weights",
      "catalog": "sub.hyperparameters.min_allowed_weights",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.hyperparameters.min_allowed_weights",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.max_weight_limit": [
    "BTV11-014",
    "Flat client API removed",
    "sub.hyperparameters.max_weight_limit(...)",
    {
      "status": "verified",
      "read": "max_weight_limit",
      "expected": "sub.hyperparameters.max_weight_limit",
      "catalog": "sub.hyperparameters.max_weight_limit",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.hyperparameters.max_weight_limit",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_max_weight_limit": [
    "BTV11-014",
    "Flat client API removed",
    "sub.hyperparameters.max_weight_limit(...)",
    {
      "status": "verified",
      "read": "max_weight_limit",
      "expected": "sub.hyperparameters.max_weight_limit",
      "catalog": "sub.hyperparameters.max_weight_limit",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.hyperparameters.max_weight_limit",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.weights_rate_limit": [
    "BTV11-014",
    "Flat client API removed",
    "sub.hyperparameters.weights_rate_limit(...)",
    {
      "status": "verified",
      "read": "weights_rate_limit",
      "expected": "sub.hyperparameters.weights_rate_limit",
      "catalog": "sub.hyperparameters.weights_rate_limit",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.hyperparameters.weights_rate_limit",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_weights_rate_limit": [
    "BTV11-014",
    "Flat client API removed",
    "sub.hyperparameters.weights_rate_limit(...)",
    {
      "status": "verified",
      "read": "weights_rate_limit",
      "expected": "sub.hyperparameters.weights_rate_limit",
      "catalog": "sub.hyperparameters.weights_rate_limit",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.hyperparameters.weights_rate_limit",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.blocks_since_last_step": [
    "BTV11-014",
    "Flat client API removed",
    "sub.epochs.blocks_since_last_step(...)",
    {
      "status": "verified",
      "read": "blocks_since_last_step",
      "expected": "sub.epochs.blocks_since_last_step",
      "catalog": "sub.epochs.blocks_since_last_step",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.epochs.blocks_since_last_step",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_blocks_since_last_step": [
    "BTV11-014",
    "Flat client API removed",
    "sub.epochs.blocks_since_last_step(...)",
    {
      "status": "verified",
      "read": "blocks_since_last_step",
      "expected": "sub.epochs.blocks_since_last_step",
      "catalog": "sub.epochs.blocks_since_last_step",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.epochs.blocks_since_last_step",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.blocks_until_next_epoch": [
    "BTV11-014",
    "Flat client API removed",
    "sub.epochs.blocks_until_next_epoch(...)",
    {
      "status": "verified",
      "read": "blocks_until_next_epoch",
      "expected": "sub.epochs.blocks_until_next_epoch",
      "catalog": "sub.epochs.blocks_until_next_epoch",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.epochs.blocks_until_next_epoch",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_blocks_until_next_epoch": [
    "BTV11-014",
    "Flat client API removed",
    "sub.epochs.blocks_until_next_epoch(...)",
    {
      "status": "verified",
      "read": "blocks_until_next_epoch",
      "expected": "sub.epochs.blocks_until_next_epoch",
      "catalog": "sub.epochs.blocks_until_next_epoch",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.epochs.blocks_until_next_epoch",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.next_epoch_start_block": [
    "BTV11-014",
    "Flat client API removed",
    "sub.epochs.next_epoch_start_block(...)",
    {
      "status": "verified",
      "read": "next_epoch_start_block",
      "expected": "sub.epochs.next_epoch_start_block",
      "catalog": "sub.epochs.next_epoch_start_block",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.epochs.next_epoch_start_block",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.get_next_epoch_start_block": [
    "BTV11-014",
    "Flat client API removed",
    "sub.epochs.next_epoch_start_block(...)",
    {
      "status": "verified",
      "read": "next_epoch_start_block",
      "expected": "sub.epochs.next_epoch_start_block",
      "catalog": "sub.epochs.next_epoch_start_block",
      "sdk": {
        "version": "11.3.18",
        "path": "sub.epochs.next_epoch_start_block",
        "status": "verified",
        "parameters": {
          "block": false,
          "netuid": true
        }
      }
    }
  ],
  "sub.add_stake": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.AddStake(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet). Preserve limit or transfer-all semantics with the corresponding variant.",
    {
      "expected": "bt.AddStake",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.AddStake",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.remove_stake": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.RemoveStake(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.RemoveStake",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.RemoveStake",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.set_weights": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.SetWeights(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.SetWeights",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.SetWeights",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.transfer": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.Transfer(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet). Preserve limit or transfer-all semantics with the corresponding variant.",
    {
      "expected": "bt.Transfer",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.Transfer",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.serve_axon": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.ServeAxon(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.ServeAxon",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.ServeAxon",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.register_subnet": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.RegisterSubnet(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.RegisterSubnet",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.RegisterSubnet",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.root_register": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.RootRegister(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.RootRegister",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.RootRegister",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.burned_register": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.BurnedRegister(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.BurnedRegister",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.BurnedRegister",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.swap_stake": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.SwapStake(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.SwapStake",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.SwapStake",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.move_stake": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.MoveStake(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.MoveStake",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.MoveStake",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.transfer_stake": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.TransferStake(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.TransferStake",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.TransferStake",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.set_auto_stake": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.SetAutoStake(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.SetAutoStake",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.SetAutoStake",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.unstake_all": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.UnstakeAll(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.UnstakeAll",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.UnstakeAll",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.commit_weights": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.CommitWeights(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.CommitWeights",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.CommitWeights",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.reveal_weights": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.RevealWeights(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.RevealWeights",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.RevealWeights",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.set_identity": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.SetIdentity(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.SetIdentity",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.SetIdentity",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.set_subnet_identity": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.SetSubnetIdentity(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.SetSubnetIdentity",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.SetSubnetIdentity",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.set_children": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.SetChildren(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.SetChildren",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.SetChildren",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.start_call": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.StartCall(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.StartCall",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.StartCall",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.lock_stake": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.LockStake(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.LockStake",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.LockStake",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.move_lock": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.MoveLock(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.MoveLock",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.MoveLock",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.set_take": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.SetTake(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.SetTake",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.SetTake",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.add_proxy": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.AddProxy(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.AddProxy",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.AddProxy",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.remove_proxy": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.RemoveProxy(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.RemoveProxy",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.RemoveProxy",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.unstake": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.RemoveStake(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet). Preserve limit or transfer-all semantics with the corresponding variant.",
    {
      "expected": "bt.RemoveStake",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.RemoveStake",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.register": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.BurnedRegister(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.BurnedRegister",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.BurnedRegister",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.add_stake_multiple": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.Batch(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.Batch",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.Batch",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "sub.unstake_multiple": [
    "BTV11-014",
    "Flat client API removed",
    "intent = bt.Batch(...). Inspect client.plan(intent, wallet) and review units and limits before client.execute(intent, wallet).",
    {
      "expected": "bt.Batch",
      "status": "unknown",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.Batch",
        "status": "unknown",
        "parameters": null
      },
      "catalog_status": "verified"
    }
  ],
  "BT_SUBTENSOR_NETWORK": [
    "BTV11-016",
    "Legacy environment variable",
    "BT_NETWORK",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "BT_WALLET_NAME": [
    "BTV11-016",
    "Legacy environment variable",
    "BT_WALLET",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "BT_SUBTENSOR_CHAIN_ENDPOINT": [
    "BTV11-016",
    "Legacy environment variable",
    "Pass a ws:// URL as the network. BT_CHAIN_ENDPOINT overrides local.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "BTCLI_CONFIG_PATH": [
    "BTV11-016",
    "Legacy environment variable",
    "BTCLI_CONFIG (move ~/.bittensor/config.yml to the new ~/.bittensor/btcli.json format)",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "BT_NO_PARSE_CLI_ARGS": [
    "BTV11-016",
    "Legacy environment variable",
    "Removed. The SDK never parses CLI arguments.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "BT_LOGGING_*": [
    "BTV11-016",
    "Legacy environment variable",
    "Removed. Use standard logging.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "BT_AXON_*": [
    "BTV11-016",
    "Legacy environment variable",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "BT_PRIORITY_*": [
    "BTV11-016",
    "Legacy environment variable",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "BT_MEV_PROTECTION": [
    "BTV11-016",
    "Legacy environment variable",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "mock=True": [
    "BTV11-008",
    "Mock backend removed",
    "Use a Docker localnet or simnet for integration tests.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "--chain": [
    "BTV11-019",
    "Legacy btcli flag",
    "--network / -n (name or ws:// URL)",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "--hotkey": [
    "BTV11-019",
    "Legacy btcli flag",
    "--wallet-hotkey / -H",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "--json-out": [
    "BTV11-019",
    "Legacy btcli flag",
    "--json",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "--json-output": [
    "BTV11-019",
    "Legacy btcli flag",
    "--json",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "--mev-protection": [
    "BTV11-019",
    "Legacy btcli flag",
    "--mev-shield",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "--name": [
    "BTV11-019",
    "Legacy btcli flag",
    "--wallet / -w",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "--no-mev-protection": [
    "BTV11-019",
    "Legacy btcli flag",
    "--no-mev-shield",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "--no-prompt": [
    "BTV11-019",
    "Legacy btcli flag",
    "--yes / -y",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "--proxy": [
    "BTV11-019",
    "Legacy btcli flag",
    "--proxy-for NAME",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "--subtensor.chain_endpoint": [
    "BTV11-019",
    "Legacy btcli flag",
    "--network / -n (name or ws:// URL)",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "--subtensor.network": [
    "BTV11-019",
    "Legacy btcli flag",
    "--network / -n (name or ws:// URL)",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "--wallet-name": [
    "BTV11-019",
    "Legacy btcli flag",
    "--wallet / -w",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "--wallet.hotkey": [
    "BTV11-019",
    "Legacy btcli flag",
    "--wallet-hotkey / -H",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "--wallet.name": [
    "BTV11-019",
    "Legacy btcli flag",
    "--wallet / -w",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "--wallet.path": [
    "BTV11-019",
    "Legacy btcli flag",
    "--wallet-path",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "config add-proxy": [
    "BTV11-020",
    "Changed btcli command",
    "btcli proxy book add",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "config proxies": [
    "BTV11-020",
    "Changed btcli command",
    "btcli proxy book list",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "config remove-proxy": [
    "BTV11-020",
    "Changed btcli command",
    "btcli proxy book remove",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "crowd contribute": [
    "BTV11-020",
    "Changed btcli command",
    "btcli tx contribute-crowdloan",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "crowd create": [
    "BTV11-020",
    "Changed btcli command",
    "btcli tx create-crowdloan",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "crowd dissolve": [
    "BTV11-020",
    "Changed btcli command",
    "btcli tx dissolve-crowdloan",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "crowd finalize": [
    "BTV11-020",
    "Changed btcli command",
    "btcli tx finalize-crowdloan",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "crowd refund": [
    "BTV11-020",
    "Changed btcli command",
    "btcli tx refund-crowdloan",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "crowd update": [
    "BTV11-020",
    "Changed btcli command",
    "Review the crowdloan update intents under btcli tx. Check the field to update.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "crowd withdraw": [
    "BTV11-020",
    "Changed btcli command",
    "btcli tx withdraw-crowdloan",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "root show": [
    "BTV11-020",
    "Changed btcli command",
    "btcli root list --mine",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "root show --hotkey": [
    "BTV11-020",
    "Changed btcli command",
    "btcli root list X",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "root subscribe": [
    "BTV11-020",
    "Changed btcli command",
    "btcli stake add --netuid 0 --hotkey X --amount N",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "stake process-claim": [
    "BTV11-020",
    "Changed btcli command",
    "btcli tx claim-root-with-hotkey --hotkey ...",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "stake set-claim": [
    "BTV11-020",
    "Changed btcli command",
    "btcli root claim",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "subnets check-start": [
    "BTV11-020",
    "Changed btcli command",
    "btcli sudo check-start",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "subnets get-identity": [
    "BTV11-020",
    "Changed btcli command",
    "btcli sudo get-identity",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "subnets mechanisms": [
    "BTV11-020",
    "Changed btcli command",
    "btcli sudo mechanisms",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "subnets set-identity": [
    "BTV11-020",
    "Changed btcli command",
    "btcli sudo set-identity",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "subnets set-symbol": [
    "BTV11-020",
    "Changed btcli command",
    "btcli sudo set-symbol",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "subnets start": [
    "BTV11-020",
    "Changed btcli command",
    "btcli sudo start",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "deriv close": [
    "BTV11-021",
    "Removed btcli command",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "deriv market": [
    "BTV11-021",
    "Removed btcli command",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "deriv open": [
    "BTV11-021",
    "Removed btcli command",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "deriv positions": [
    "BTV11-021",
    "Removed btcli command",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "deriv quote": [
    "BTV11-021",
    "Removed btcli command",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "deriv topup": [
    "BTV11-021",
    "Removed btcli command",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "liquidity add": [
    "BTV11-021",
    "Removed btcli command",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "liquidity list": [
    "BTV11-021",
    "Removed btcli command",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "liquidity modify": [
    "BTV11-021",
    "Removed btcli command",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "liquidity remove": [
    "BTV11-021",
    "Removed btcli command",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "sudo proposals": [
    "BTV11-021",
    "Removed btcli command",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "sudo senate": [
    "BTV11-021",
    "Removed btcli command",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "sudo senate-vote": [
    "BTV11-021",
    "Removed btcli command",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "view dashboard": [
    "BTV11-021",
    "Removed btcli command",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "wallet announce-coldkey-swap": [
    "BTV11-021",
    "Removed btcli command",
    "Removed. No equivalent.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "extrinsic_fee": [
    "BTV11-022",
    "Transaction result or option changed",
    "Use ExtrinsicResult.fee.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "bittensor.result.ExtrinsicResult.fee",
        "status": "verified",
        "parameters": null
      }
    }
  ],
  "extrinsic_receipt": [
    "BTV11-022",
    "Transaction result or option changed",
    "Use .block_hash, .extrinsic_id, .events or .explorer_url.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "mev_protection": [
    "BTV11-022",
    "Transaction result or option changed",
    "Use mev_shield on execute.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "raise_error": [
    "BTV11-022",
    "Transaction result or option changed",
    "For raise_error=True call result.raise_for_failure() instead.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "Balance.from_tao": [
    "BTV11-023",
    "Balance API changed",
    "Use Balance.from_tao(amount) for TAO or Balance.from_alpha(amount, netuid=...) for alpha.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "BalanceTypeError": [
    "BTV11-023",
    "Balance API changed",
    "Use TypeError.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "BalanceUnitMismatchError": [
    "BTV11-023",
    "Balance API changed",
    "Use bt.UnitMismatchError.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "tao": [
    "BTV11-024",
    "Review possible alpha balance",
    "If this is alpha, .tao raises. Use .amount for native units.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "requires-python": [
    "BTV11-025",
    "Python constraint outside SDK support",
    "Review Python support. The v11 SDK supports 3.10 through 3.14.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "bittensor constraints": [
    "BTV11-026",
    "Conflicting bittensor constraints across files",
    "Reconcile incompatible bittensor requirements before upgrading.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    }
  ],
  "X-Bittensor-Crypto": [
    "BTV11-027",
    "Request controls the trusted scheme",
    "Remove the header-derived expected_crypto_type. Pin the sender scheme in server-owned configuration.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.http_auth.verify",
        "status": "verified",
        "parameters": {
          "allowed_skew": false,
          "body": true,
          "expected_crypto_type": false,
          "headers": true,
          "max_age": false,
          "method": true,
          "nonce_store": false,
          "now_ns": false,
          "path": true,
          "require_receiver": false,
          "self_hotkey_ss58": true
        }
      }
    },
    "https://www.bittensor.com/docs/guides/signed-requests"
  ],
  "expected_crypto_type": [
    "BTV11-028",
    "No trusted verifier configuration found",
    "Set expected_crypto_type from trusted configuration or call bt.http_auth.configure_verifier for this receiver in each worker.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.http_auth.configure_verifier",
        "status": "verified",
        "parameters": {
          "self_hotkey_ss58": true,
          "trusted_sender_schemes": true
        }
      }
    },
    "https://www.bittensor.com/docs/guides/signed-requests"
  ],
  "miner route": [
    "BTV11-029",
    "No local verifier found on a possible miner route",
    "Verify raw body bytes and the encoded request target via bt.http_auth.verify before parsing. Check external dependencies manually.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.http_auth.verify",
        "status": "verified",
        "parameters": {
          "allowed_skew": false,
          "body": true,
          "expected_crypto_type": false,
          "headers": true,
          "max_age": false,
          "method": true,
          "nonce_store": false,
          "now_ns": false,
          "path": true,
          "require_receiver": false,
          "self_hotkey_ss58": true
        }
      }
    },
    "https://www.bittensor.com/docs/guides/signed-requests"
  ],
  "caller.hotkey_ss58": [
    "BTV11-030",
    "No caller authorization decision found",
    "Check the verified caller.hotkey_ss58 against an allowlist or a trusted stake policy before doing work.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "bt.http_auth.verify",
        "status": "verified",
        "parameters": {
          "allowed_skew": false,
          "body": true,
          "expected_crypto_type": false,
          "headers": true,
          "max_age": false,
          "method": true,
          "nonce_store": false,
          "now_ns": false,
          "path": true,
          "require_receiver": false,
          "self_hotkey_ss58": true
        }
      }
    },
    "https://www.bittensor.com/docs/guides/signed-requests"
  ],
  "credential literal": [
    "BTV11-031",
    "Possible embedded credential",
    "Remove the literal, rotate any exposed credential and use a secret manager.",
    {
      "status": "guide-only",
      "sdk": {
        "version": "11.3.18",
        "path": "",
        "status": "unknown",
        "parameters": null
      }
    },
    "https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html"
  ]
};
