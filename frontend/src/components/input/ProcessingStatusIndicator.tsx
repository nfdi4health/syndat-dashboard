import React from "react";
import axios from "axios";
import { Alert, LinearProgress } from "@mui/material";
import MessageUtils from "../../utils/MessageUtils";

/**
 * Processing can take several minutes for large datasets, so give the request
 * a generous client side timeout instead of relying on the axios default
 * (which never times out) or on the proxy (which may cut the connection).
 */
export const PROCESSING_REQUEST_TIMEOUT_MS = 20 * 60 * 1000;

type State = {
  triggerSuccess: Boolean;
  processingActive: Boolean;
  triggerFailure: Boolean;
  uploadResponseMessage: String;
};

type Props = {
  resource: string;
  /** Start the request as soon as this card becomes active. */
  start: boolean;
  /** Called once the request settled, successfully or not. */
  onFinish?: (resource: string) => void;
};

class ProcessingStatusIndicator extends React.Component<Props, State> {
  private started = false;

  constructor(props: Props) {
    super(props);
    this.state = {
      triggerSuccess: false,
      processingActive: false,
      triggerFailure: false,
      uploadResponseMessage: "",
    };
  }

  componentDidMount() {
    if (this.props.start) {
      this.triggerBackendProcessing();
    }
  }

  componentDidUpdate(prevProps: Props) {
    if (!prevProps.start && this.props.start) {
      this.triggerBackendProcessing();
    }
  }

  processLabel = () =>
    this.props.resource.replace("/", " > ").replaceAll("_", " ");

  finish = () => {
    const { onFinish, resource } = this.props;
    if (onFinish) {
      onFinish(resource);
    }
  };

  triggerBackendProcessing = () => {
    if (this.started) {
      return;
    }
    this.started = true;

    this.setState({
      triggerSuccess: false,
      triggerFailure: false,
      processingActive: true,
      uploadResponseMessage: "",
    });

    axios
      .patch(
        `${process.env.REACT_APP_API_BASE_URL}/datasets/default/${this.props.resource}`,
        undefined,
        { timeout: PROCESSING_REQUEST_TIMEOUT_MS }
      )
      .then((response) => {
        this.setState({
          triggerSuccess: true,
          processingActive: false,
          triggerFailure: false,
          uploadResponseMessage: `Status ${response.status}: ${response.data?.message ?? ""}`,
        });
      })
      .catch((error) => {
        this.setState({
          triggerSuccess: false,
          processingActive: false,
          triggerFailure: true,
          uploadResponseMessage: `Processing failed: ${MessageUtils.describeError(error)}`,
        });
      })
      .then(() => this.finish());
  };

  renderTriggerResponse = () => {
    if (this.state.triggerSuccess) {
      return (
        <Alert severity="success">
          <b>{this.processLabel()} </b> computation successful!
        </Alert>
      );
    } else if (this.state.triggerFailure) {
      return <Alert severity="error">{this.state.uploadResponseMessage}</Alert>;
    } else if (this.state.processingActive) {
      return (
        <Alert severity="warning">
          <b>{this.processLabel()} </b> computing.. <LinearProgress />
        </Alert>
      );
    } else {
      return (
        <Alert severity="info">
          <b>{this.processLabel()} </b> queued.
        </Alert>
      );
    }
  };

  render() {
    return this.renderTriggerResponse();
  }
}

export default ProcessingStatusIndicator;
