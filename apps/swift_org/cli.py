from apps.cli_base import main_guard
from apps.swift_org import SwiftOrgClient

if __name__ == '__main__':
    main_guard(SwiftOrgClient)
